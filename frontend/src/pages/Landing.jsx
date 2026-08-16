import React, { useState } from 'react';
import { Copy, Check, Terminal, Cpu, GitPullRequest, Search, CheckCircle } from 'lucide-react';

export function Landing({ onGoToDashboard }) {
  const [copied, setCopied] = useState(false);
  const command = 'pip install apidoctor && apidoctor scan https://github.com/user/repo';

  const copyCommand = () => {
    navigator.clipboard.writeText(command);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="ad-container">
      {/* Hero */}
      <section className="ad-hero">
        <p className="ad-hero-eyebrow">Open source · Python Dependency Repair</p>
        <h1 className="ad-hero-title">
          Your dependencies break.<br />
          We <em>fix</em> them.
        </h1>
        <p className="ad-hero-desc">
          APIDoctor monitors Python projects for breaking API changes, generates AST-guided fixes with Claude AI, and opens pull requests automatically.
        </p>

        <div className="ad-hero-actions">
          <button className="ad-btn ad-btn-primary" onClick={onGoToDashboard}>
            Launch Dashboard
          </button>
          <a
            href="https://github.com/Hazammm/FYP"
            target="_blank"
            rel="noreferrer"
            className="ad-btn ad-btn-ghost"
          >
            Read the Docs
          </a>
        </div>
      </section>

      {/* Quick Start Terminal */}
      <section>
        <div className="ad-section-header">
          <h2 className="ad-eyebrow">Quick Start</h2>
        </div>

        <div className="ad-code-block">
          <div className="ad-code-header">
            <span>install</span>
            <button
              onClick={copyCommand}
              style={{ background: 'none', border: 'none', color: 'inherit', cursor: 'pointer' }}
            >
              {copied ? <Check size={14} color="#22c55e" /> : <Copy size={14} />}
            </button>
          </div>
          <div className="ad-code-body">
            <div className="ad-prompt-line">
              <span className="ad-prompt-symbol">$</span>
              <span>{command}</span>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section>
        <div className="ad-section-header">
          <h2 className="ad-eyebrow">Key Features</h2>
        </div>

        <div className="ad-grid-2">
          <div className="ad-card">
            <Search size={24} color="#22d3ee" style={{ marginBottom: '0.75rem' }} />
            <h3 style={{ marginBottom: '0.5rem', fontSize: '1.1rem' }}>AST-Level Analysis</h3>
            <p style={{ color: 'var(--ad-text-secondary)', fontSize: '0.9rem' }}>
              Uses libcst concrete syntax trees for accurate code scanning rather than fragile regex matching.
            </p>
          </div>

          <div className="ad-card">
            <Cpu size={24} color="#22d3ee" style={{ marginBottom: '0.75rem' }} />
            <h3 style={{ marginBottom: '0.5rem', fontSize: '1.1rem' }}>LLM Patch Generation</h3>
            <p style={{ color: 'var(--ad-text-secondary)', fontSize: '0.9rem' }}>
              Claude AI analyzes changelogs and signature changes to rewrite only the affected code lines safely.
            </p>
          </div>

          <div className="ad-card">
            <GitPullRequest size={24} color="#22d3ee" style={{ marginBottom: '0.75rem' }} />
            <h3 style={{ marginBottom: '0.5rem', fontSize: '1.1rem' }}>Automated Pull Requests</h3>
            <p style={{ color: 'var(--ad-text-secondary)', fontSize: '0.9rem' }}>
              Creates branches, applies validated diffs, and opens reviewable GitHub PRs with confidence scores.
            </p>
          </div>

          <div className="ad-card">
            <CheckCircle size={24} color="#22d3ee" style={{ marginBottom: '0.75rem' }} />
            <h3 style={{ marginBottom: '0.5rem', fontSize: '1.1rem' }}>Validation Pipeline</h3>
            <p style={{ color: 'var(--ad-text-secondary)', fontSize: '0.9rem' }}>
              Validates syntax, verifies minimality, and runs test suites to assign confidence ratings.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
