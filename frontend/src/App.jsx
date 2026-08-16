import React, { useState, useEffect } from 'react';
import { Topbar } from './components/Topbar';
import { Landing } from './pages/Landing';
import { Dashboard } from './pages/Dashboard';

export default function App() {
  const [activeTab, setActiveTab] = useState('landing');
  const [theme, setTheme] = useState('dark');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme(prev => prev === 'dark' ? 'light' : 'dark');
  };

  return (
    <div>
      <Topbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        theme={theme}
        toggleTheme={toggleTheme}
      />
      <main>
        {activeTab === 'landing' ? (
          <Landing onGoToDashboard={() => setActiveTab('dashboard')} />
        ) : (
          <Dashboard />
        )}
      </main>
    </div>
  );
}
