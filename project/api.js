import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000'; // Double check this matches your terminal output

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const brainxApi = {
    // Chat with the AI
    chat: async (message, sessionId = null) => {
        const response = await api.post('/chat', {
            message,
            session_id: sessionId
        });
        return response.data;
    },

    // Send feedback (1 or -1)
    sendFeedback: async (sessionId, userMsg, aiReply, rating) => {
        const response = await api.post('/feedback', {
            session_id: sessionId,
            user_msg: userMsg,
            ai_reply: aiReply,
            rating: rating
        });
        return response.data;
    },

    // Manual Q&A injection
    teach: async (question, answer) => {
        const response = await api.post('/teach', { question, answer });
        return response.data;
    },

    // Get learning progress
    getProgress: async () => {
        const response = await api.get('/progress');
        return response.data;
    },

    // Get full system stats
    getStats: async () => {
        const response = await api.get('/stats');
        return response.data;
    }
};
