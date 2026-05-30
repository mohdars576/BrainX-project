import React, { useState, useEffect, useRef } from 'react';
import { brainxApi } from './api';
import { Send, Activity, MessageSquare, ThumbsUp, ThumbsDown, Brain, Zap, Database, PlusCircle, LayoutDashboard, Radio } from 'lucide-react';

export default function BrainXDashboard() {
    // UI State
    const [activeTab, setActiveTab] = useState('chat'); // 'chat' or 'knowledge'
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [stats, setStats] = useState(null);
    const [detailedStats, setDetailedStats] = useState({});
    const [loading, setLoading] = useState(false);
    const [sessionId, setSessionId] = useState(null);
    const scrollRef = useRef(null);

    // Teach State
    const [teachData, setTeachData] = useState({ question: '', answer: '' });

    // Fetch progress and stats on load
    useEffect(() => {
        const loadStats = async () => {
            try {
                const data = await brainxApi.getProgress();
                setStats(data);
                const fullStats = await brainxApi.getStats();
                setDetailedStats(fullStats);
            } catch (e) { console.error("Failed to fetch stats", e); }
        };
        loadStats();
        const interval = setInterval(loadStats, 5000); 
        return () => clearInterval(interval);
    }, []);

    useEffect(() => {
        scrollRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    const handleSendMessage = async (e) => {
        e.preventDefault();
        if (!input.trim() || loading) return;

        const userMsg = { role: 'user', content: input };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setLoading(true);

        try {
            const res = await brainxApi.chat(input, sessionId);
            setSessionId(res.session_id);
            setMessages(prev => [...prev, { 
                role: 'ai', 
                content: res.reply || res.answer || "I received an empty response.", 
                source: res.source,
                mode: res.mode,
                userPrompt: input // Store the prompt for feedback
            }]);
        } catch (err) {
            setMessages(prev => [...prev, { role: 'ai', content: "Error: Connection lost." }]);
        } finally {
            setLoading(false);
        }
    };

    const handleFeedback = async (message, rating) => {
        if (!sessionId) return;
        try {
            await brainxApi.sendFeedback(
                sessionId,
                message.userPrompt,
                message.content,
                rating
            );
            // Optional: Show a "thank you" toast or UI change
        } catch (e) {
            console.error("Failed to send feedback", e);
        }
    };

    const handleTeach = async (e) => {
        e.preventDefault();
        if (!teachData.question || !teachData.answer) return;
        setLoading(true);
        try {
            await brainxApi.teach(teachData.question, teachData.answer);
            setTeachData({ question: '', answer: '' });
            alert("BrainX has successfully integrated this knowledge.");
        } catch (e) {
            console.error("Teaching failed", e);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex h-screen bg-[#0b0d12] text-gray-100 font-sans selection:bg-blue-500/30">
            {/* Animated Background Pattern */}
            <div className="fixed inset-0 pointer-events-none opacity-20" style={{ backgroundImage: 'radial-gradient(#2563eb 0.5px, transparent 0.5px)', backgroundSize: '24px 24px' }}></div>
            
            {/* SIDEBAR */}
            <aside className="w-72 bg-[#0f111a]/80 backdrop-blur-xl border-r border-white/5 p-6 flex flex-col z-20">
                <div className="flex items-center gap-3 mb-10">
                    <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center shadow-[0_0_20px_rgba(37,99,235,0.4)]">
                        <Brain size={22} className="text-white" />
                    </div>
                    <h1 className="text-xl font-black tracking-tighter uppercase">Brain<span className="text-blue-500">X</span></h1>
                </div>

                <nav className="space-y-2 flex-1">
                    <div className="text-[10px] font-bold text-blue-500/50 uppercase tracking-[0.3em] mb-4 pl-2">Core Access</div>
                    
                    <button 
                        onClick={() => setActiveTab('chat')}
                        className={`w-full flex items-center gap-3 px-4 py-3.5 rounded-2xl transition-all duration-300 ${activeTab === 'chat' ? 'bg-blue-600/10 text-blue-400 border border-blue-500/20 shadow-[0_0_15px_rgba(37,99,235,0.1)]' : 'text-gray-500 hover:bg-white/5 hover:text-gray-300'}`}
                    >
                        <MessageSquare size={18} /> <span className="text-sm font-semibold tracking-wide">Neural Chat</span>
                    </button>

                    <button 
                        onClick={() => setActiveTab('knowledge')}
                        className={`w-full flex items-center gap-3 px-4 py-3.5 rounded-2xl transition-all duration-300 ${activeTab === 'knowledge' ? 'bg-blue-600/10 text-blue-400 border border-blue-500/20 shadow-[0_0_15px_rgba(37,99,235,0.1)]' : 'text-gray-500 hover:bg-white/5 hover:text-gray-300'}`}
                    >
                        <Database size={18} /> <span className="text-sm font-semibold tracking-wide">Knowledge Vault</span>
                    </button>

                    <div className="pt-8 text-[10px] font-bold text-blue-500/50 uppercase tracking-[0.3em] mb-4 pl-2">System Telemetry</div>
                    <div className="p-4 bg-white/[0.03] rounded-2xl border border-white/5 space-y-4">
                        <div className="flex justify-between text-sm mb-2">
                            <span className="text-gray-500 text-[10px] font-bold uppercase">Synapse Index</span>
                            <span className="text-blue-400 font-mono text-xs">{stats?.percent_complete || '0%'}</span>
                        </div>
                        <div className="w-full bg-white/5 h-1.5 rounded-full overflow-hidden">
                            <div 
                                className="bg-gradient-to-r from-blue-600 to-indigo-400 h-full transition-all duration-1000 shadow-[0_0_10px_rgba(37,99,235,0.5)]" 
                                style={{ width: `${stats?.percent_complete || 0}%` }}
                            ></div>
                        </div>
                        
                        <div className="flex items-center justify-between text-xs text-gray-500 px-2">
                            <div className="flex items-center gap-2"><Zap size={14} className="text-yellow-500"/> Capacity</div>
                            <span className="text-gray-300">{detailedStats.total_synapses || '---'} pts</span>
                        </div>
                        <div className="flex items-center justify-between text-xs text-gray-500 px-2">
                            <div className="flex items-center gap-2"><Brain size={14} className="text-purple-500"/> IQ Level</div>
                            <span className="text-gray-300">{detailedStats.iq_score || 'Calculating...'}</span>
                        </div>
                    </div>
                </nav>

                <div className="mt-auto p-4 rounded-2xl bg-gradient-to-br from-blue-500/5 to-transparent border border-white/5">
                    <div className="flex items-center gap-2 mb-2">
                        <Radio size={12} className="text-green-500 animate-pulse" />
                        <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">{stats?.mode || 'SYNCING'}</span>
                    </div>
                    <p className="text-[10px] text-gray-500 leading-relaxed">
                        {stats?.message || 'Establishing uplink...'}
                    </p>
                </div>
            </aside>

            {/* MAIN CHAT AREA */}
            <main className="flex-1 flex flex-col relative z-10">
                <header className="h-20 border-b border-white/5 flex items-center justify-between px-10 bg-[#0b0d12]/50 backdrop-blur-xl sticky top-0 z-30">
                    <div className="flex flex-col">
                        <div className="flex items-center gap-2">
                            <div className="w-2 h-2 bg-blue-500 rounded-full shadow-[0_0_8px_rgba(59,130,246,1)]"></div>
                            <span className="text-xs font-bold uppercase tracking-[0.2em] text-gray-400">Environment Main</span>
                        </div>
                    </div>
                    <div className="flex items-center gap-4">
                        <div className="px-3 py-1 rounded-full bg-white/5 border border-white/10 text-[10px] font-mono text-blue-400">
                            SID: {sessionId?.split('-')[0] || 'X-000'}
                        </div>
                    </div>
                </header>

                {activeTab === 'chat' ? (
                    <>
                        <div className="flex-1 overflow-y-auto px-10 py-8 space-y-8 scrollbar-hide">
                            {messages.length === 0 && (
                                <div className="h-full flex flex-col items-center justify-center text-center space-y-6 opacity-30">
                                    <LayoutDashboard size={64} className="text-blue-500" />
                                    <div className="space-y-2">
                                        <p className="uppercase text-xs font-black tracking-[0.5em] text-blue-500">Neural Link Standby</p>
                                        <p className="text-[10px] text-gray-400 max-w-xs">Initialize communication protocol to interact with BrainX intelligence.</p>
                                    </div>
                                </div>
                            )}
                            {messages.map((m, i) => (
                                <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                                    <div className={`max-w-[70%] p-5 rounded-3xl ${
                                        m.role === 'user' 
                                        ? 'bg-gradient-to-br from-blue-600 to-indigo-700 text-white shadow-[0_10px_30px_rgba(37,99,235,0.2)] rounded-tr-none' 
                                        : 'bg-white/[0.03] border border-white/5 text-gray-200 shadow-2xl rounded-tl-none backdrop-blur-sm'
                                    }`}>
                                        {m.role === 'ai' && (
                                            <div className="flex items-center gap-2 mb-3">
                                                <span className="text-[9px] font-black px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/30 uppercase tracking-tighter">
                                                    {m.mode}
                                                </span>
                                            </div>
                                        )}
                                        <p className="text-[13px] leading-relaxed whitespace-pre-wrap font-medium">{m.content}</p>
                                        {m.role === 'ai' && (
                                            <div className="mt-4 pt-3 border-t border-white/5 flex items-center justify-between">
                                                <span className="text-[9px] text-gray-500 font-bold uppercase tracking-widest">Source: {m.source}</span>
                                                <div className="flex gap-2">
                                                    <button 
                                                        onClick={() => handleFeedback(m, 1)}
                                                        className="p-1.5 rounded-lg hover:bg-white/5 hover:text-green-400 transition-colors"
                                                    ><ThumbsUp size={14}/></button>
                                                    <button 
                                                        onClick={() => handleFeedback(m, -1)}
                                                        className="p-1.5 rounded-lg hover:bg-white/5 hover:text-red-400 transition-colors"
                                                    ><ThumbsDown size={14}/></button>
                                                </div>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ))}
                            <div ref={scrollRef} />
                        </div>

                        <div className="p-8">
                            <form onSubmit={handleSendMessage} className="relative max-w-4xl mx-auto">
                                <input 
                                    type="text"
                                    value={input}
                                    onChange={(e) => setInput(e.target.value)}
                                    placeholder="Execute query string..."
                                    className="w-full bg-white/[0.02] border border-white/10 rounded-[2rem] py-5 pl-8 pr-20 focus:outline-none focus:border-blue-500/50 focus:bg-white/[0.04] transition-all shadow-2xl backdrop-blur-lg placeholder:text-gray-600 text-sm"
                                />
                                <button 
                                    type="submit"
                                    disabled={loading}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center hover:bg-blue-500 disabled:opacity-50 transition shadow-lg shadow-blue-500/20"
                                >
                                    {loading ? (
                                        <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                                    ) : (
                                        <Send size={18} />
                                    )}
                                </button>
                            </form>
                        </div>
                    </>
                ) : (
                    /* KNOWLEDGE BASE / TEACH VIEW */
                    <div className="flex-1 p-12 overflow-y-auto relative">
                        <div className="max-w-3xl mx-auto space-y-10">
                            <div className="space-y-2">
                                <h2 className="text-4xl font-black tracking-tight flex items-center gap-4">Knowledge <span className="text-blue-500">Injection</span></h2>
                                <p className="text-gray-500 text-sm font-medium">Calibrate neural weights by providing high-confidence supervised training data.</p>
                            </div>

                            <form onSubmit={handleTeach} className="space-y-8 bg-white/[0.02] p-10 rounded-[2.5rem] border border-white/5 shadow-3xl backdrop-blur-sm">
                                <div className="space-y-2">
                                    <label className="text-xs font-bold text-gray-500 uppercase">Neural Stimulus (Question)</label>
                                    <textarea 
                                        value={teachData.question}
                                        onChange={e => setTeachData({...teachData, question: e.target.value})}
                                        className="w-full bg-black/20 border border-white/10 rounded-2xl p-5 focus:outline-none focus:border-blue-500 h-24 resize-none text-sm transition-all"
                                        placeholder="Input trigger question..."
                                    />
                                </div>
                                <div className="space-y-2">
                                    <label className="text-xs font-bold text-gray-500 uppercase">Neural Response (Answer)</label>
                                    <textarea 
                                        value={teachData.answer}
                                        onChange={e => setTeachData({...teachData, answer: e.target.value})}
                                        className="w-full bg-black/20 border border-white/10 rounded-2xl p-5 focus:outline-none focus:border-blue-500 h-40 resize-none text-sm transition-all"
                                        placeholder="Map target output response..."
                                    />
                                </div>
                                <button 
                                    type="submit"
                                    className="w-full py-5 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 rounded-2xl font-bold transition-all shadow-[0_10px_30px_rgba(37,99,235,0.3)] flex items-center justify-center gap-3 text-sm tracking-widest uppercase"
                                >
                                    <Radio size={20} className="animate-pulse" /> Finalize Injection
                                </button>
                            </form>
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}