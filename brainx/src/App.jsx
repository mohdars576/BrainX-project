import React, { useState, useEffect } from 'react';
import './index.css';
import NameEntry from './components/NameEntry';
import Dashboard from './components/Dashboard';

function App() {
  const [userName, setUserName] = useState('');
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    // Check if user name exists in localStorage
    const savedName = localStorage.getItem('brainxUserName');
    if (savedName) {
      setUserName(savedName);
      setIsLoggedIn(true);
    }
  }, []);

  const handleNameSubmit = (name) => {
    setUserName(name);
    setIsLoggedIn(true);
    localStorage.setItem('brainxUserName', name);
  };

  const handleLogout = () => {
    setUserName('');
    setIsLoggedIn(false);
    localStorage.removeItem('brainxUserName');
  };

  return (
    <div className="min-h-screen bg-brand-dark">
      {isLoggedIn ? (
        <Dashboard userName={userName} onLogout={handleLogout} />
      ) : (
        <NameEntry onSubmit={handleNameSubmit} />
      )}
    </div>
  );
}

export default App;
