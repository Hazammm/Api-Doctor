import React, { useState, useEffect } from 'react';
import { Topbar } from './components/Topbar';
import { Landing } from './pages/Landing';
import { Dashboard } from './pages/Dashboard';
import { ScanDetail } from './pages/ScanDetail';

export default function App() {
  const [activeTab, setActiveTab] = useState('landing');
  const [selectedScanId, setSelectedScanId] = useState(null);
  const [theme, setTheme] = useState('dark');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme(prev => prev === 'dark' ? 'light' : 'dark');
  };

  const handleSelectScan = (id) => {
    setSelectedScanId(id);
    setActiveTab('detail');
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
        {activeTab === 'landing' && (
          <Landing onGoToDashboard={() => setActiveTab('dashboard')} />
        )}
        {activeTab === 'dashboard' && (
          <Dashboard onSelectScan={handleSelectScan} />
        )}
        {activeTab === 'detail' && selectedScanId && (
          <ScanDetail scanId={selectedScanId} onBack={() => setActiveTab('dashboard')} />
        )}
      </main>
    </div>
  );
}

