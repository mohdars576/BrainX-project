"""
BrainX AI Backend Example - Flask
This is a simple example backend server to work with the BrainX AI frontend.

Installation:
    pip install flask flask-cors

Running:
    python backend_example.py

The server will run on http://localhost:8000
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Store conversation history
conversations = {}


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


@app.route('/chat', methods=['POST'])
def chat():
    """
    Main chat endpoint
    
    Expected request JSON:
    {
        "message": "user message",
        "userName": "user name"
    }
    
    Response JSON:
    {
        "response": "AI response"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        user_message = data.get('message', '').strip()
        user_name = data.get('userName', 'User').strip()
        
        if not user_message:
            return jsonify({"error": "Message cannot be empty"}), 400
        
        # Initialize conversation for this user if not exists
        if user_name not in conversations:
            conversations[user_name] = []
        
        # Store user message
        conversations[user_name].append({
            "role": "user",
            "content": user_message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Generate AI response (replace with your AI logic)
        ai_response = generate_response(user_message, user_name)
        
        # Store AI response
        conversations[user_name].append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now().isoformat()
        })
        
        return jsonify({
            "response": ai_response,
            "status": "success"
        })
    
    except Exception as e:
        print(f"Error in /chat endpoint: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500


def generate_response(user_message, user_name):
    """
    Generate AI response
    
    Replace this function with your actual AI logic:
    - Call OpenAI API
    - Use local LLM
    - Use custom ML model
    - Database lookups
    - etc.
    """
    
    # Simple example responses based on keywords
    message_lower = user_message.lower()
    
    if 'hello' in message_lower or 'hi' in message_lower:
        return f"Hello {user_name}! 👋 How can I help you today? I'm BrainX AI, your intelligent assistant."
    
    elif 'how are you' in message_lower:
        return f"I'm doing great, {user_name}! Thanks for asking. I'm here and ready to help with anything you need. What's on your mind?"
    
    elif 'who are you' in message_lower:
        return "I'm BrainX AI, an advanced AI assistant designed to help you with a wide range of tasks. I can answer questions, provide information, write content, code, and much more. What would you like help with?"
    
    elif 'thank you' in message_lower or 'thanks' in message_lower:
        return "You're welcome! 😊 Happy to help. Feel free to ask me anything else!"
    
    elif 'bye' in message_lower or 'goodbye' in message_lower:
        return f"Goodbye, {user_name}! It was great chatting with you. Come back anytime! 👋"
    
    else:
        # Default response - in production, use actual AI
        return f"Thank you for your message, {user_name}. You said: '{user_message}'\n\n" \
               f"This is a demo response. To enable full AI capabilities, integrate with:\n" \
               f"- OpenAI API (GPT-4, GPT-3.5)\n" \
               f"- Anthropic API (Claude)\n" \
               f"- Google PaLM / Gemini\n" \
               f"- Local LLMs (Llama, Mistral)\n" \
               f"- Or any other AI service\n\n" \
               f"What specific AI model would you like to integrate?"


@app.route('/conversations/<user_name>', methods=['GET'])
def get_conversation(user_name):
    """Get conversation history for a user"""
    if user_name in conversations:
        return jsonify({
            "userName": user_name,
            "messages": conversations[user_name]
        })
    else:
        return jsonify({
            "userName": user_name,
            "messages": []
        })


@app.route('/conversations/<user_name>', methods=['DELETE'])
def clear_conversation(user_name):
    """Clear conversation history for a user"""
    if user_name in conversations:
        del conversations[user_name]
        return jsonify({"status": "success", "message": "Conversation cleared"})
    else:
        return jsonify({"status": "success", "message": "No conversation to clear"})


@app.route('/stats', methods=['GET'])
def stats():
    """Get server statistics"""
    total_users = len(conversations)
    total_messages = sum(len(msgs) for msgs in conversations.values())
    
    return jsonify({
        "total_users": total_users,
        "total_messages": total_messages,
        "server_time": datetime.now().isoformat()
    })


if __name__ == '__main__':
    print("""
    ╔════════════════════════════════════════╗
    ║     BrainX AI Backend Example          ║
    ║     Server Starting...                 ║
    ╠════════════════════════════════════════╣
    ║  🚀 API URL: http://localhost:8000     ║
    ║  📝 Chat endpoint: /chat (POST)        ║
    ║  ✅ Health check: /health (GET)        ║
    ║  📊 Stats: /stats (GET)                ║
    ╚════════════════════════════════════════╝
    """)
    
    app.run(debug=True, host='0.0.0.0', port=8000)
