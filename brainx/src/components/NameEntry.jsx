import React, { useState } from 'react';
import { Brain } from 'lucide-react';

function NameEntry({ onSubmit }) {
  const [name, setName] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (name.trim()) {
      setIsLoading(true);
      setTimeout(() => {
        onSubmit(name.trim());
        setIsLoading(false);
      }, 600);
    }
  };

  return (
    <div className="min-h-screen gradient-bg flex items-center justify-center px-4">
      <div className="absolute inset-0 bg-gradient-to-br from-blue-900/10 to-purple-900/10 pointer-events-none"></div>
      
      <div className="relative w-full max-w-md">
        {/* Animated background blur */}
        <div className="absolute inset-0 rounded-2xl bg-gradient-to-r from-blue-600/20 to-purple-600/20 blur-3xl opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>

        {/* Main Card */}
        <div className="relative bg-brand-darker/80 backdrop-blur-xl rounded-2xl p-8 border border-blue-500/20 shadow-2xl">
          {/* Logo and Title */}
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gradient-to-br from-blue-600 to-blue-400 mb-4 shadow-lg">
              <Brain className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold text-white mb-2">
              Brain<span className="bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">X</span>
            </h1>
            <p className="text-blue-300/70 text-sm">Advanced AI Assistant</p>
          </div>

          {/* Welcome Message */}
          <div className="mb-8 text-center">
            <p className="text-gray-300/80 text-lg">
              Welcome to your personal AI companion
            </p>
          </div>

          {/* Name Input Form */}
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="relative group">
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Enter your name"
                className="w-full px-4 py-3 bg-brand-dark/50 border border-blue-500/30 rounded-lg text-white placeholder-gray-400/60 focus:outline-none focus:border-blue-500/60 focus:ring-1 focus:ring-blue-500/30 transition-all duration-300"
                disabled={isLoading}
                autoFocus
              />
              <div className="absolute inset-0 rounded-lg bg-gradient-to-r from-blue-600/0 to-purple-600/0 group-hover:from-blue-600/5 group-hover:to-purple-600/5 pointer-events-none transition-all duration-300"></div>
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={!name.trim() || isLoading}
              className="w-full py-3 px-4 bg-gradient-to-r from-blue-600 to-blue-500 hover:from-blue-500 hover:to-blue-400 disabled:from-gray-600 disabled:to-gray-500 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-all duration-300 transform hover:scale-105 disabled:hover:scale-100 shadow-lg hover:shadow-blue-500/50 btn-hover"
            >
              {isLoading ? (
                <span className="flex items-center justify-center">
                  <span className="inline-block w-4 h-4 border-2 border-gray-300 border-t-white rounded-full animate-spin mr-2"></span>
                  Entering...
                </span>
              ) : (
                'Enter Dashboard'
              )}
            </button>
          </form>

          {/* Footer Info */}
          <div className="mt-8 pt-6 border-t border-blue-500/10 text-center">
            <p className="text-gray-400/60 text-xs">
              Your conversations are secure and private
            </p>
          </div>
        </div>

        {/* Decorative Elements */}
        <div className="absolute top-0 left-0 w-1 h-1 bg-blue-400 rounded-full opacity-50"></div>
        <div className="absolute bottom-0 right-0 w-1 h-1 bg-purple-400 rounded-full opacity-50"></div>
      </div>
    </div>
  );
}

export default NameEntry;
