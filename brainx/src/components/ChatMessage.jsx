import React, { useState, useEffect } from 'react';
import { Copy, Check } from 'lucide-react';

function ChatMessage({ message }) {
  const [displayedText, setDisplayedText] = useState('');
  const [isCopied, setIsCopied] = useState(false);
  const [isTyping, setIsTyping] = useState(message.sender === 'ai');

  useEffect(() => {
    if (message.sender === 'ai') {
      let index = 0;
      const typingSpeed = 30; // milliseconds per character
      setDisplayedText('');
      setIsTyping(true);

      const typeMessage = setInterval(() => {
        if (index < message.text.length) {
          setDisplayedText(message.text.substring(0, index + 1));
          index++;
        } else {
          setIsTyping(false);
          clearInterval(typeMessage);
        }
      }, typingSpeed);

      return () => clearInterval(typeMessage);
    } else {
      setDisplayedText(message.text);
      setIsTyping(false);
    }
  }, [message]);

  const escapeHtml = (text) =>
    text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');

  const inlineFormat = (text) => {
    return escapeHtml(text)
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/__(.+?)__/g, '<u>$1</u>');
  };

  const formatMessageHtml = (text) => {
    const lines = text.split(/\r?\n/);
    let html = '';
    let inList = null;

    const closeList = () => {
      if (inList === 'ul') {
        html += '</ul>';
      } else if (inList === 'ol') {
        html += '</ol>';
      }
      inList = null;
    };

    lines.forEach((line, index) => {
      const trimmed = line.trim();

      if (trimmed === '') {
        closeList();
        html += '<p>&nbsp;</p>';
        return;
      }

      const bulletMatch = trimmed.match(/^[-*]\s+(.+)$/);
      const numberMatch = trimmed.match(/^(\d+)\.\s+(.+)$/);

      if (bulletMatch) {
        if (inList !== 'ul') {
          closeList();
          html += '<ul class="list-disc list-inside space-y-1 mb-2">';
          inList = 'ul';
        }
        html += `<li>${inlineFormat(bulletMatch[1])}</li>`;
      } else if (numberMatch) {
        if (inList !== 'ol') {
          closeList();
          html += '<ol class="list-decimal list-inside space-y-1 mb-2">';
          inList = 'ol';
        }
        html += `<li>${inlineFormat(numberMatch[2])}</li>`;
      } else {
        closeList();
        html += `<p>${inlineFormat(line)}</p>`;
      }
    });

    closeList();
    return html;
  };

  const renderContent = () => {
    if (message.sender === 'ai' && !isTyping) {
      return (
        <div
          className="message-content text-sm leading-relaxed break-words whitespace-pre-wrap"
          dangerouslySetInnerHTML={{ __html: formatMessageHtml(message.text) }}
        />
      );
    }

    return (
      <p className="text-sm leading-relaxed break-words whitespace-pre-wrap">
        {displayedText}
        {isTyping && <span className="typing-cursor"></span>}
      </p>
    );
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(message.text);
    setIsCopied(true);
    setTimeout(() => setIsCopied(false), 2000);
  };

  return (
    <div
      className={`message-appear flex ${
        message.sender === 'user' ? 'justify-end' : 'justify-start'
      }`}
    >
      <div
        className={`max-w-xs lg:max-w-2xl px-4 py-3 rounded-lg ${
          message.sender === 'user'
            ? 'bg-blue-600/30 border border-blue-500/50 text-blue-50'
            : 'bg-brand-darker/50 border border-blue-500/20 text-gray-100 group relative'
        }`}
      >
        {renderContent()}

        {/* Timestamp */}
        <p
          className={`text-xs mt-1 ${
            message.sender === 'user'
              ? 'text-blue-200/60'
              : 'text-gray-400/60'
          }`}
        >
          {message.timestamp}
        </p>

        {/* Copy Button for AI Messages */}
        {message.sender === 'ai' && !isTyping && (
          <button
            onClick={handleCopy}
            className="absolute -right-8 top-0 p-1 text-gray-400 hover:text-blue-400 opacity-0 group-hover:opacity-100 transition-all duration-200"
            title="Copy message"
          >
            {isCopied ? (
              <Check className="w-4 h-4 text-green-400" />
            ) : (
              <Copy className="w-4 h-4" />
            )}
          </button>
        )}
      </div>
    </div>
  );
}

export default ChatMessage;
