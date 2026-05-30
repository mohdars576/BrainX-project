/**
 * BrainX AI Backend Example - Node.js/Express
 * This is a simple example backend server to work with the BrainX AI frontend.
 * 
 * Installation:
 *   npm install express cors body-parser
 * 
 * Running:
 *   node backend_example.js
 * 
 * The server will run on http://localhost:8000
 */

const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');

const app = express();
const PORT = 8000;

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

// Store conversation history
const conversations = {};

/**
 * Health check endpoint
 */
app.get('/health', (req, res) => {
  res.json({
    status: 'healthy',
    timestamp: new Date().toISOString(),
    service: 'BrainX AI Backend'
  });
});

/**
 * Main chat endpoint
 * 
 * Expected request JSON:
 * {
 *   "message": "user message",
 *   "userName": "user name"
 * }
 * 
 * Response JSON:
 * {
 *   "response": "AI response"
 * }
 */
app.post('/chat', (req, res) => {
  try {
    const { message, userName } = req.body;

    // Validation
    if (!message || typeof message !== 'string' || !message.trim()) {
      return res.status(400).json({ error: 'Message cannot be empty' });
    }

    if (!userName || typeof userName !== 'string' || !userName.trim()) {
      return res.status(400).json({ error: 'User name is required' });
    }

    const userMessage = message.trim();
    const cleanUserName = userName.trim();

    // Initialize conversation for this user if not exists
    if (!conversations[cleanUserName]) {
      conversations[cleanUserName] = [];
    }

    // Store user message
    conversations[cleanUserName].push({
      role: 'user',
      content: userMessage,
      timestamp: new Date().toISOString()
    });

    // Generate AI response (replace with your AI logic)
    const aiResponse = generateResponse(userMessage, cleanUserName);

    // Store AI response
    conversations[cleanUserName].push({
      role: 'assistant',
      content: aiResponse,
      timestamp: new Date().toISOString()
    });

    res.json({
      response: aiResponse,
      status: 'success'
    });

  } catch (error) {
    console.error('Error in /chat endpoint:', error.message);
    res.status(500).json({
      error: 'Internal server error',
      details: error.message
    });
  }
});

/**
 * Get conversation history for a user
 */
app.get('/conversations/:userName', (req, res) => {
  const { userName } = req.params;
  
  if (conversations[userName]) {
    res.json({
      userName: userName,
      messages: conversations[userName]
    });
  } else {
    res.json({
      userName: userName,
      messages: []
    });
  }
});

/**
 * Clear conversation history for a user
 */
app.delete('/conversations/:userName', (req, res) => {
  const { userName } = req.params;
  
  if (conversations[userName]) {
    delete conversations[userName];
  }
  
  res.json({
    status: 'success',
    message: 'Conversation cleared'
  });
});

/**
 * Get server statistics
 */
app.get('/stats', (req, res) => {
  const totalUsers = Object.keys(conversations).length;
  const totalMessages = Object.values(conversations).reduce(
    (sum, msgs) => sum + msgs.length,
    0
  );

  res.json({
    totalUsers: totalUsers,
    totalMessages: totalMessages,
    serverTime: new Date().toISOString()
  });
});

/**
 * Generate AI response
 * Replace this function with your actual AI logic:
 * - Call OpenAI API
 * - Use local LLM
 * - Use custom ML model
 * - Database lookups
 * - etc.
 */
function generateResponse(userMessage, userName) {
  const messageLower = userMessage.toLowerCase();

  if (messageLower.includes('hello') || messageLower.includes('hi')) {
    return `Hello ${userName}! 👋 How can I help you today? I'm BrainX AI, your intelligent assistant.`;
  }

  if (messageLower.includes('how are you')) {
    return `I'm doing great, ${userName}! Thanks for asking. I'm here and ready to help with anything you need. What's on your mind?`;
  }

  if (messageLower.includes('who are you')) {
    return "I'm BrainX AI, an advanced AI assistant designed to help you with a wide range of tasks. I can answer questions, provide information, write content, code, and much more. What would you like help with?";
  }

  if (messageLower.includes('thank you') || messageLower.includes('thanks')) {
    return "You're welcome! 😊 Happy to help. Feel free to ask me anything else!";
  }

  if (messageLower.includes('bye') || messageLower.includes('goodbye')) {
    return `Goodbye, ${userName}! It was great chatting with you. Come back anytime! 👋`;
  }

  // Default response - in production, use actual AI
  return `Thank you for your message, ${userName}. You said: "${userMessage}"\n\n` +
    `This is a demo response. To enable full AI capabilities, integrate with:\n` +
    `- OpenAI API (GPT-4, GPT-3.5)\n` +
    `- Anthropic API (Claude)\n` +
    `- Google PaLM / Gemini\n` +
    `- Local LLMs (Llama, Mistral)\n` +
    `- Or any other AI service\n\n` +
    `What specific AI model would you like to integrate?`;
}

// 404 handler
app.use((req, res) => {
  res.status(404).json({
    error: 'Endpoint not found',
    path: req.path,
    method: req.method
  });
});

// Error handler
app.use((error, req, res, next) => {
  console.error('Unhandled error:', error);
  res.status(500).json({
    error: 'Internal server error',
    details: error.message
  });
});

// Start server
app.listen(PORT, () => {
  console.log(`
╔════════════════════════════════════════╗
║     BrainX AI Backend Example          ║
║     Server Starting...                 ║
╠════════════════════════════════════════╣
║  🚀 API URL: http://localhost:${PORT}     ║
║  📝 Chat endpoint: /chat (POST)        ║
║  ✅ Health check: /health (GET)        ║
║  📊 Stats: /stats (GET)                ║
╚════════════════════════════════════════╝
  `);
});

module.exports = app;
