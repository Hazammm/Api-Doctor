import React from 'react';
import { ShieldAlert, Sun, Moon } from 'lucide-react';

export function Topbar({ activeTab, setActiveTab, theme, toggleTheme }) {
  return (
    <header className="ad-topbar">
      <a href="#" className="ad-brand" onClick={() => setActiveTab('landing')}>
        <ShieldAlert className="ad-brand-icon" />
        <span>APIDoctor</span>
      </a>

      <nav className="ad-nav">
        <span
          className={`ad-nav-link ${activeTab === 'landing' ? 'active' : ''}`}
          onClick={() => setActiveTab('landing')}
        >
          Product
        </span>
        <span
          className={`ad-nav-link ${activeTab === 'dashboard' ? 'active' : ''}`}
          onClick={() => setActiveTab('dashboard')}
        >
          Dashboard
        </span>
        <a
          href="https://github.com/Hazammm/FYP"
          target="_blank"
          rel="noreferrer"
          className="ad-nav-link"
        >
          GitHub
        </a>

        <button className="ad-theme-btn" onClick={toggleTheme} aria-label="Toggle theme">
          {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
        </button>
      </nav>
    </header>
  );
}
