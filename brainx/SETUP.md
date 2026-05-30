# 🚀 BrainX AI - Complete Setup Guide

## 📋 Prerequisites

Before starting, ensure you have installed:

- **Node.js**: 16.0 or higher ([Download](https://nodejs.org/))
- **npm**: Comes with Node.js, or use [yarn](https://yarnpkg.com/) / [pnpm](https://pnpm.io/)

Check your versions:

```bash
node --version
npm --version
```

---

## 🛠️ Frontend Setup

### Step 1: Install Dependencies

```bash
cd BrainX
npm install
```

This will install all required packages:

- React 18
- Vite (build tool)
- Tailwind CSS (styling)
- Lucide React (icons)
- Axios (HTTP requests)

### Step 2: Configure Backend URL

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and set your backend URL:

```
REACT_APP_API_URL=http://localhost:8000
```

**For Production:**

```
REACT_APP_API_URL=https://your-production-api.com
```

### Step 3: Start Development Server

```bash
npm run dev
```

The application will automatically open at **http://localhost:3000**

✅ You should see the BrainX AI landing page!

---

## 🔧 Backend Setup

Choose one of the example backends to get started:

### Option A: Python (Flask) Backend

**Install Dependencies:**

```bash
pip install flask flask-cors
```

**Run the Backend:**

```bash
python backend_example.py
```

You should see:

```
 ╔════════════════════════════════════════╗
 ║     BrainX AI Backend Example          ║
 ║     Server Starting...                 ║
 ╠════════════════════════════════════════╣
 ║  🚀 API URL: http://localhost:8000     ║
 ║  📝 Chat endpoint: /chat (POST)        ║
 ║  ✅ Health check: /health (GET)        ║
 ║  📊 Stats: /stats (GET)                ║
 ╚════════════════════════════════════════╝
```

### Option B: Node.js (Express) Backend

**Install Dependencies:**

```bash
npm install express cors body-parser
```

**Run the Backend:**

```bash
node backend_example.js
```

You should see the same startup message.

---

## ✅ Testing the Setup

### 1. Check Backend Health

Open your browser or use curl:

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{
  "status": "healthy",
  "timestamp": "2024-05-30T10:55:39.855Z",
  "service": "BrainX AI Backend"
}
```

### 2. Test in Frontend

1. Go to http://localhost:3000
2. Enter your name (e.g., "John Doe")
3. Click "Enter Dashboard"
4. Type a message and hit send
5. You should see the AI response with typing animation! ✨

---

## 🏗️ Production Build

### Build for Production

```bash
npm run build
```

This creates an optimized `dist/` folder.

### Preview Production Build Locally

```bash
npm run preview
```

### Deploy to Hosting

1. **Vercel** (Recommended for Vite)

   ```bash
   npm i -g vercel
   vercel
   ```

2. **Netlify**
   - Connect your Git repository
   - Build command: `npm run build`
   - Publish directory: `dist`

3. **Traditional Hosting** (Apache, Nginx, etc.)
   - Upload contents of `dist/` folder
   - Configure server to serve `index.html` for all routes

---

## 🎨 Customization Guide

### Change Theme Colors

Edit `tailwind.config.js`:

```javascript
colors: {
  'brand-dark': '#0a0e27',      // Main background
  'brand-darker': '#0f1424',    // Card background
  'brand-accent': '#3b82f6',    // Primary button color
  'brand-accent-light': '#60a5fa', // Light accent
}
```

### Adjust Typing Speed

Edit `src/components/ChatMessage.jsx`:

```javascript
const typingSpeed = 30; // milliseconds per character
// Lower value = faster typing
// Higher value = slower typing
```

### Customize AI Response Handling

Edit `src/components/Dashboard.jsx`, in the `handleSendMessage` function:

```javascript
const data = await response.json();
const aiMessage = {
  id: Date.now() + 1,
  text: data.response || "Default message",
  sender: "ai",
  timestamp: new Date().toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  }),
};
```

---

## 🔗 Connecting to Your AI Service

### OpenAI API Integration

**Backend Example (Python):**

```python
import openai

openai.api_key = "your-api-key"

def generate_response(user_message, user_name):
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are BrainX AI, a helpful assistant."},
            {"role": "user", "content": user_message}
        ]
    )
    return response.choices[0].message.content
```

**Backend Example (Node.js):**

```javascript
const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

async function generateResponse(userMessage, userName) {
  const completion = await openai.chat.completions.create({
    model: "gpt-3.5-turbo",
    messages: [
      { role: "system", content: "You are BrainX AI, a helpful assistant." },
      { role: "user", content: userMessage },
    ],
  });
  return completion.choices[0].message.content;
}
```

### Anthropic Claude Integration

**Python:**

```python
import anthropic

def generate_response(user_message, user_name):
    client = anthropic.Anthropic(api_key="your-api-key")
    message = client.messages.create(
        model="claude-3-opus-20240229",
        messages=[
            {"role": "user", "content": user_message}
        ]
    )
    return message.content[0].text
```

---

## 🐛 Troubleshooting

### Frontend Won't Load

**Problem:** "Cannot find module" or "Module not found"

```bash
# Solution: Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
npm run dev
```

**Problem:** Port 3000 already in use

```bash
# Solution: Use a different port
npm run dev -- --port 3001
```

### Backend Connection Issues

**Problem:** "Failed to fetch from backend" / CORS error

**Solution 1:** Check backend is running

```bash
curl http://localhost:8000/health
```

**Solution 2:** Verify API URL in `.env`

```
REACT_APP_API_URL=http://localhost:8000
```

**Solution 3:** Ensure CORS is enabled in backend (example provided)

**Problem:** Empty AI responses

**Solution:** Backend might not be generating responses properly

```bash
# Test endpoint directly
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello","userName":"Test"}'
```

### Typing Animation Not Working

**Problem:** Text appears all at once, no animation

**Solution:** Check ChatMessage.jsx is imported in Dashboard.jsx

```bash
# Clear cache and restart
rm -rf .next node_modules/.vite
npm run dev
```

---

## 📊 Project Structure Quick Reference

```
BrainX/
├── src/
│   ├── components/
│   │   ├── NameEntry.jsx     # 👤 Name entry page
│   │   ├── Dashboard.jsx     # 💬 Main chat interface
│   │   └── ChatMessage.jsx   # 💭 Message with animations
│   ├── App.jsx               # 🎯 Main component
│   ├── config.js             # ⚙️ Configuration
│   └── main.jsx              # 📍 React entry point
├── index.html                # 📄 HTML file
├── package.json              # 📦 Dependencies
├── vite.config.js            # ⚡ Vite config
├── tailwind.config.js        # 🎨 Tailwind config
├── postcss.config.js         # 🔧 PostCSS config
├── backend_example.py        # 🐍 Python backend
├── backend_example.js        # 🟢 Node.js backend
└── README.md                 # 📖 Main documentation
```

---

## 🚀 Quick Start Commands

```bash
# Clone and setup
cd BrainX
npm install

# Frontend development
npm run dev

# Backend (Python)
python backend_example.py

# Backend (Node.js)
node backend_example.js

# Production build
npm run build
npm run preview
```

---

## 📞 Need Help?

1. Check the README.md for features and API details
2. Review console logs for error messages
3. Test backend endpoints with curl
4. Verify `.env` configuration
5. Check Node.js and Python versions

---

## ✨ You're All Set!

Your BrainX AI application is ready to go! 🎉

**Next Steps:**

1. ✅ Frontend running on http://localhost:3000
2. ✅ Backend running on http://localhost:8000
3. ✅ Enter your name and start chatting
4. 🚀 Connect your AI service (OpenAI, Claude, etc.)
5. 🌐 Deploy to production

Happy coding! 💻
