# BrainX AI - Advanced AI Chat Frontend

A modern, sleek AI chat interface frontend built with React, Vite, and Tailwind CSS. Features a dark theme similar to DeepSeek with typing animations and a beautiful user experience.

## ✨ Features

- **Beautiful Dark Theme**: Inspired by modern AI interfaces like DeepSeek
- **Typing Animation**: AI responses display with smooth letter-by-letter typing animation
- **User-Friendly Flow**: Name entry → Dashboard → Chat with AI
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile devices
- **Chat History**: Messages are saved to localStorage
- **Real-time Chat**: Connect to any backend API
- **Copy Functionality**: Easy copy-to-clipboard for AI responses
- **Smooth Animations**: Fade-in effects and interactive UI elements
- **Mobile Sidebar**: Collapsible navigation on mobile devices

## 🚀 Quick Start

### Prerequisites

- Node.js 16+ and npm (or yarn/pnpm)

### Installation

1. **Clone or navigate to the project directory**

```bash
cd BrainX
```

2. **Install dependencies**

```bash
npm install
```

3. **Configure Backend URL**
   Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Edit `.env` and update the API URL:

```
REACT_APP_API_URL=http://localhost:8000
```

4. **Start Development Server**

```bash
npm run dev
```

The application will open automatically at `http://localhost:3000`

## 📁 Project Structure

```
BrainX/
├── src/
│   ├── components/
│   │   ├── NameEntry.jsx       # Landing page for name entry
│   │   ├── Dashboard.jsx       # Main chat interface
│   │   └── ChatMessage.jsx     # Individual message component with typing animation
│   ├── App.jsx                 # Main app component
│   ├── main.jsx                # React entry point
│   ├── index.css               # Global styles and animations
│   └── config.js               # Configuration (API URLs)
├── index.html                  # HTML entry point
├── package.json                # Dependencies
├── vite.config.js              # Vite configuration
├── tailwind.config.js          # Tailwind CSS configuration
├── postcss.config.js           # PostCSS configuration
├── .env.example                # Environment variables template
└── .gitignore                  # Git ignore rules
```

## ⚙️ Backend Integration

The frontend expects a backend API with the following endpoint:

### POST `/chat`

**Request:**

```json
{
  "message": "user message here",
  "userName": "John Doe"
}
```

**Response:**

```json
{
  "response": "AI response here"
}
```

### Backend Setup Examples

#### Python (Flask)

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message')
    user_name = data.get('userName')

    # Your AI logic here
    response = f"Hello {user_name}, you said: {user_message}"

    return jsonify({"response": response})

if __name__ == '__main__':
    app.run(debug=True, port=8000)
```

#### Node.js (Express)

```javascript
const express = require("express");
const cors = require("cors");

const app = express();
app.use(cors());
app.use(express.json());

app.post("/chat", (req, res) => {
  const { message, userName } = req.body;

  // Your AI logic here
  const response = `Hello ${userName}, you said: ${message}`;

  res.json({ response });
});

app.listen(8000, () => {
  console.log("Server running on http://localhost:8000");
});
```

## 🏗️ Building for Production

1. **Build the project**

```bash
npm run build
```

2. **Preview the build**

```bash
npm run preview
```

The optimized production files will be in the `dist/` directory.

3. **Deploy**
   - Upload the contents of `dist/` to your hosting service
   - Update the `REACT_APP_API_URL` in your `.env` to point to your production backend
   - Rebuild and redeploy

## 🎨 Customization

### Change Colors

Edit `tailwind.config.js` to modify the color scheme:

```javascript
colors: {
  'brand-dark': '#0a0e27',      // Main background
  'brand-darker': '#0f1424',    // Card background
  'brand-accent': '#3b82f6',    // Primary accent
}
```

### Adjust Typing Speed

Edit `src/components/ChatMessage.jsx`:

```javascript
const typingSpeed = 30; // milliseconds per character (lower = faster)
```

### Change API Endpoint

Edit `src/config.js`:

```javascript
export const API_BASE_URL = "https://your-api.com";
```

## 🔧 Development

### Available Scripts

```bash
# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build locally
npm run preview

# Run linter (if configured)
npm run lint
```

## 📱 Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

## 🔒 Features Details

### User Session Management

- User names are stored in localStorage
- Chat history is persisted in localStorage
- Users can logout and clear their session

### Message Handling

- User messages appear instantly
- AI responses have smooth typing animation
- Messages are timestamped
- Copy-to-clipboard functionality for AI responses

### Error Handling

- Network errors are caught and displayed
- User-friendly error messages
- Fallback messages if backend is unavailable

## 🐛 Troubleshooting

### Backend Connection Issues

1. Ensure backend server is running
2. Check `REACT_APP_API_URL` in `.env`
3. Verify CORS is enabled on backend
4. Check browser console for error messages

### Styling Issues

1. Clear browser cache (`Ctrl+Shift+Delete`)
2. Rebuild with `npm run build`
3. Check Tailwind CSS is properly configured

### Typing Animation Not Working

1. Verify ChatMessage component is imported correctly
2. Check browser console for JavaScript errors
3. Ensure message.text is a string

## 📦 Dependencies

- **React 18**: UI library
- **Vite**: Build tool
- **Tailwind CSS**: Utility-first CSS framework
- **Axios**: HTTP client (optional, can use fetch)
- **Lucide React**: Icon library

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues and enhancement requests.

## 📞 Support

For issues, questions, or suggestions, please open an issue on the project repository.

---

**Built with ❤️ for AI enthusiasts**
