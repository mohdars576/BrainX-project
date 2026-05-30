"""
model.py - BrainX GPT Model
GPT-style Transformer with Knowledge Distillation support.
Learns FROM Groq's answers as teacher signals.
"""

import math
import torch
import torch.nn as nn
import torch.nn.functional as F


class ModelConfig:
    # GPT-2 Small equivalent (~117M params)
    vocab_size:  int   = 32000
    embed_dim:   int   = 768
    num_layers:  int   = 12
    num_heads:   int   = 12
    ff_dim:      int   = 3072
    max_seq_len: int   = 1024
    dropout:     float = 0.1

    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)


class MultiHeadAttention(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        assert cfg.embed_dim % cfg.num_heads == 0
        self.head_dim  = cfg.embed_dim // cfg.num_heads
        self.num_heads = cfg.num_heads
        self.embed_dim = cfg.embed_dim
        self.qkv      = nn.Linear(cfg.embed_dim, 3 * cfg.embed_dim)
        self.out_proj  = nn.Linear(cfg.embed_dim, cfg.embed_dim)
        self.dropout   = nn.Dropout(cfg.dropout)

    def forward(self, x, mask=None):
        B, T, C = x.shape
        qkv = self.qkv(x).reshape(B, T, 3, self.num_heads, self.head_dim)
        qkv = qkv.permute(2, 0, 3, 1, 4)
        q, k, v = qkv[0], qkv[1], qkv[2]
        scale = math.sqrt(self.head_dim)
        attn  = (q @ k.transpose(-2, -1)) / scale
        if mask is not None:
            attn = attn.masked_fill(mask == 0, float('-inf'))
        attn = F.softmax(attn, dim=-1)
        attn = self.dropout(attn)
        out  = (attn @ v).transpose(1, 2).reshape(B, T, C)
        return self.out_proj(out)


class FeedForward(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(cfg.embed_dim, cfg.ff_dim),
            nn.GELU(),
            nn.Dropout(cfg.dropout),
            nn.Linear(cfg.ff_dim, cfg.embed_dim),
            nn.Dropout(cfg.dropout),
        )

    def forward(self, x):
        return self.net(x)


class TransformerBlock(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.ln1  = nn.LayerNorm(cfg.embed_dim)
        self.attn = MultiHeadAttention(cfg)
        self.ln2  = nn.LayerNorm(cfg.embed_dim)
        self.ff   = FeedForward(cfg)

    def forward(self, x, mask=None):
        x = x + self.attn(self.ln1(x), mask)
        x = x + self.ff(self.ln2(x))
        return x


class GPTModel(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.cfg         = cfg
        self.token_embed = nn.Embedding(cfg.vocab_size, cfg.embed_dim)
        self.pos_embed   = nn.Embedding(cfg.max_seq_len, cfg.embed_dim)
        self.drop        = nn.Dropout(cfg.dropout)
        self.blocks      = nn.ModuleList([TransformerBlock(cfg) for _ in range(cfg.num_layers)])
        self.ln_final    = nn.LayerNorm(cfg.embed_dim)
        self.lm_head     = nn.Linear(cfg.embed_dim, cfg.vocab_size, bias=False)
        self.lm_head.weight = self.token_embed.weight
        self.apply(self._init_weights)

    def _init_weights(self, module):
        if isinstance(module, (nn.Linear, nn.Embedding)):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if hasattr(module, 'bias') and module.bias is not None:
                nn.init.zeros_(module.bias)

    def _causal_mask(self, T, device):
        return torch.tril(torch.ones(T, T, device=device)).unsqueeze(0).unsqueeze(0)

    def forward(self, input_ids, targets=None):
        B, T     = input_ids.shape
        device   = input_ids.device
        pos      = torch.arange(T, device=device).unsqueeze(0)
        x        = self.drop(self.token_embed(input_ids) + self.pos_embed(pos))
        mask     = self._causal_mask(T, device)
        for block in self.blocks:
            x = block(x, mask)
        x      = self.ln_final(x)
        logits = self.lm_head(x)
        loss   = None
        if targets is not None:
            loss = F.cross_entropy(logits.view(-1, self.cfg.vocab_size), targets.view(-1))
        return logits, loss

    @torch.no_grad()
    def generate(self, input_ids, max_new_tokens=200, temperature=0.8, top_k=50):
        self.eval()
        for _ in range(max_new_tokens):
            ctx    = input_ids[:, -self.cfg.max_seq_len:]
            logits, _ = self(ctx)
            logits = logits[:, -1, :] / temperature
            if top_k is not None:
                v, _ = torch.topk(logits, top_k)
                logits[logits < v[:, -1:]] = float('-inf')
            probs     = F.softmax(logits, dim=-1)
            next_id   = torch.multinomial(probs, num_samples=1)
            input_ids = torch.cat([input_ids, next_id], dim=1)
        return input_ids

    def save(self, path: str = "brain.pth"):
        torch.save({'model_state': self.state_dict(), 'config': self.cfg.__dict__}, path)
        print(f"[Model] Saved → {path}")

    @classmethod
    def load(cls, path: str = "brain.pth", device: str = "cpu"):
        checkpoint = torch.load(path, map_location=device, weights_only=False)
        cfg   = ModelConfig(**checkpoint['config'])
        model = cls(cfg)
        model.load_state_dict(checkpoint['model_state'])
        model.to(device)
        print(f"[Model] Loaded ← {path}")
        return model
