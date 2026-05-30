# BrainX AI - API Documentation

## 🔌 Backend API Integration

This document describes the API endpoints that BrainX AI frontend expects from your backend server.

---

## 📍 Base URL

```
http://localhost:8000
```

For production:

```
https://your-production-api.com
```

---

## 🔗 Endpoints

### 1. Health Check

Check if backend is running.

**Endpoint:** `GET /health`

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-05-30T10:55:39.855Z",
  "service": "BrainX AI Backend"
}
```

**Status Code:** `200 OK`

---

### 2. Chat (Main Endpoint)

Send a message and get AI response.

**Endpoint:** `POST /chat`

**Request Headers:**

```
Content-Type: application/json
```

**Request Body:**

```json
{
  "message": "What is artificial intelligence?",
  "userName": "John Doe"
}
```

**Response:**

```json
{
  "response": "Artificial intelligence (AI) is the simulation of human intelligence processes by computers..."
}
```

**Status Codes:**

- `200 OK` - Success
- `400 Bad Request` - Invalid input (missing message or userName)
- `500 Internal Server Error` - Server error

**cURL Example:**

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello!",
    "userName": "Alice"
  }'
```

---

### 3. Get Conversation History

Retrieve all messages for a user.

**Endpoint:** `GET /conversations/{userName}`

**Response:**

```json
{
  "userName": "John Doe",
  "messages": [
    {
      "role": "user",
      "content": "Hello!",
      "timestamp": "2024-05-30T10:55:39.855Z"
    },
    {
      "role": "assistant",
      "content": "Hi there! How can I help?",
      "timestamp": "2024-05-30T10:55:45.123Z"
    }
  ]
}
```

**cURL Example:**

```bash
curl http://localhost:8000/conversations/John%20Doe
```

---

### 4. Clear Conversation

Delete conversation history for a user.

**Endpoint:** `DELETE /conversations/{userName}`

**Response:**

```json
{
  "status": "success",
  "message": "Conversation cleared"
}
```

**Status Code:** `200 OK`

**cURL Example:**

```bash
curl -X DELETE http://localhost:8000/conversations/John%20Doe
```

---

### 5. Get Server Statistics

Get general server stats.

**Endpoint:** `GET /stats`

**Response:**

```json
{
  "totalUsers": 5,
  "totalMessages": 42,
  "serverTime": "2024-05-30T10:55:39.855Z"
}
```

**Status Code:** `200 OK`

**cURL Example:**

```bash
curl http://localhost:8000/stats
```

---

## 🔄 Request/Response Flow

### Message Flow Diagram

```
Frontend (BrainX UI)
        ↓
   User enters message
        ↓
   POST /chat
   {
     "message": "user text",
     "userName": "name"
   }
        ↓
   Backend Processing
        ↓
   AI Response Generated
        ↓
   JSON Response
   {
     "response": "ai text"
   }
        ↓
   Frontend displays with
   typing animation
```

---

## 🛠️ Backend Implementation Examples

### Python (Flask)

```python
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "service": "BrainX AI Backend"
    })

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    message = data.get('message')
    user_name = data.get('userName')

    if not message or not user_name:
        return jsonify({"error": "Missing fields"}), 400

    # Your AI logic here
    response = f"Echo: {message}"

    return jsonify({"response": response})

if __name__ == '__main__':
    app.run(debug=True, port=8000)
```

### Node.js (Express)

```javascript
const express = require("express");
const cors = require("cors");

const app = express();
app.use(cors());
app.use(express.json());

app.get("/health", (req, res) => {
  res.json({
    status: "healthy",
    service: "BrainX AI Backend",
  });
});

app.post("/chat", (req, res) => {
  const { message, userName } = req.body;

  if (!message || !userName) {
    return res.status(400).json({ error: "Missing fields" });
  }

  // Your AI logic here
  const response = `Echo: ${message}`;

  res.json({ response });
});

app.listen(8000, () => console.log("Running on :8000"));
```

---

## 🤖 AI Integration Examples

### OpenAI (GPT-4/3.5)

```python
import openai

openai.api_key = "your-api-key"

def get_ai_response(message, user_name):
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": f"You are BrainX AI, helping {user_name}"},
            {"role": "user", "content": message}
        ]
    )
    return response.choices[0].message.content
```

### Anthropic Claude

```python
import anthropic

def get_ai_response(message, user_name):
    client = anthropic.Anthropic(api_key="your-api-key")
    message_response = client.messages.create(
        model="claude-3-opus-20240229",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": message}
        ]
    )
    return message_response.content[0].text
```

### Google Gemini

```python
import google.generativeai as genai

genai.configure(api_key="your-api-key")

def get_ai_response(message, user_name):
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content(message)
    return response.text
```

### Local LLM (Ollama)

```python
import requests

def get_ai_response(message, user_name):
    response = requests.post('http://localhost:11434/api/generate', json={
        "model": "llama2",
        "prompt": message,
        "stream": False
    })
    return response.json()['response']
```

---

## 📊 Request/Response Examples

### Success Response

**Request:**

```bash
POST /chat HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "message": "What is machine learning?",
  "userName": "Alice"
}
```

**Response:**

```json
HTTP/1.1 200 OK
Content-Type: application/json

{
  "response": "Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed..."
}
```

### Error Response

**Request:**

```bash
POST /chat HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "message": "Hello"
}
```

**Response:**

```json
HTTP/1.1 400 Bad Request
Content-Type: application/json

{
  "error": "Missing fields"
}
```

---

## 🔐 Security Considerations

1. **CORS**: Enable CORS for your frontend domain only

   ```python
   CORS(app, resources={
       r"/chat": {"origins": ["http://localhost:3000"]}
   })
   ```

2. **Rate Limiting**: Prevent abuse

   ```python
   from flask_limiter import Limiter
   limiter = Limiter(app, key_func=lambda: request.remote_addr)

   @app.route('/chat', methods=['POST'])
   @limiter.limit("30 per hour")
   def chat():
       ...
   ```

3. **Input Validation**: Sanitize user input

   ```python
   from bleach import clean
   message = clean(message, strip=True)
   ```

4. **API Keys**: Use environment variables
   ```python
   import os
   api_key = os.getenv('OPENAI_API_KEY')
   ```

---

## 🧪 Testing Endpoints

### Using cURL

```bash
# Health check
curl http://localhost:8000/health

# Send message
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello","userName":"Test"}'

# Get conversation
curl http://localhost:8000/conversations/Test

# Get stats
curl http://localhost:8000/stats

# Clear conversation
curl -X DELETE http://localhost:8000/conversations/Test
```

### Using Python Requests

```python
import requests

base_url = "http://localhost:8000"

# Health check
response = requests.get(f"{base_url}/health")
print(response.json())

# Send message
response = requests.post(f"{base_url}/chat", json={
    "message": "Hello!",
    "userName": "Alice"
})
print(response.json())

# Get conversation
response = requests.get(f"{base_url}/conversations/Alice")
print(response.json())
```

### Using JavaScript Fetch

```javascript
const baseUrl = "http://localhost:8000";

// Health check
fetch(`${baseUrl}/health`)
  .then((r) => r.json())
  .then((d) => console.log(d));

// Send message
fetch(`${baseUrl}/chat`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    message: "Hello!",
    userName: "Alice",
  }),
})
  .then((r) => r.json())
  .then((d) => console.log(d));
```

---

## 📈 Performance Guidelines

- **Response Time**: Aim for < 2 seconds for user experience
- **Message Size**: Keep responses under 5000 characters
- **Concurrent Users**: Scale backend accordingly
- **Database**: Use efficient queries for conversation history

---

## 🐛 Common Issues

### CORS Error

**Problem:** `Access to XMLHttpRequest blocked by CORS`

**Solution:** Enable CORS in backend

```python
from flask_cors import CORS
CORS(app)
```

### Timeout Error

**Problem:** Request takes too long

**Solution:** Add timeout to backend, optimize AI calls

### Connection Refused

**Problem:** `Connection refused` error

**Solution:**

1. Check backend is running
2. Verify port 8000 is correct
3. Check firewall settings

---

## 📚 Additional Resources

- [OpenAI API Docs](https://platform.openai.com/docs)
- [Anthropic Claude Docs](https://docs.anthropic.com)
- [Google Gemini Docs](https://ai.google.dev)
- [Flask CORS](https://flask-cors.readthedocs.io)
- [Express CORS](https://expressjs.com/en/resources/middleware/cors.html)

---

## ✅ API Checklist

- [ ] Backend running on port 8000
- [ ] Health endpoint responds with 200
- [ ] Chat endpoint accepts POST requests
- [ ] Returns response in correct format
- [ ] CORS enabled for frontend origin
- [ ] Error handling implemented
- [ ] Rate limiting configured
- [ ] Conversation history working

---

_For more info, refer to README.md and SETUP.md_
