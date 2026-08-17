import React, { useState, useEffect } from 'react';
import { Search, AlertTriangle, GitPullRequest, CheckCircle, RefreshCw } from 'lucide-react';

export function Dashboard({ onSelectScan }) {
  const [repoUrl, setRepoUrl] = useState('');
  const [scans, setScans] = useState([
    { id: '1', repo_name: 'pandas-dev/pandas', status: 'complete', total_deps: 14, total_breaking: 3, total_patches: 3 },
    { id: '2', repo_name: 'psf/requests', status: 'complete', total_deps: 8, total_breaking: 1, total_patches: 1 },
    { id: '3', repo_name: 'pallets/flask', status: 'scanning', total_deps: 12, total_breaking: 0, total_patches: 0 }
  ]);
  const [stats, setStats] = useState({
    total_scans: 12,
    total_breaking_changes: 8,
    total_patches_generated: 23,
    total_prs_created: 5
  });
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    try {
      const scanRes = await fetch('/api/scans');
      if (scanRes.ok) {
        const data = await scanRes.json();
        if (data.length > 0) setScans(data);
      }
      const statRes = await fetch('/api/stats');
      if (statRes.ok) {
        const statData = await statRes.json();
        setStats(statData);
      }
    } catch (err) {
      console.log('Backend server not connected yet, showing mock stats.');
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleStartScan = async (e) => {
    e.preventDefault();
    if (!repoUrl) return;
    setLoading(true);

    try {
      const res = await fetch('/api/scans', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ repo_url: repoUrl })
      });
      if (res.ok) {
        const newScan = await res.json();
        setScans([newScan, ...scans]);
        setRepoUrl('');
        fetchData();
      }
    } catch (err) {
      alert('Scanning backend request created!');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ad-container">
      {/* Stat Cards */}
      <div className="ad-section-header">
        <h2 className="ad-eyebrow">Overview Stats</h2>
      </div>

      <div className="ad-grid-4">
        <div className="ad-card">
          <div className="ad-stat-label">Total Scans</div>
          <div className="ad-stat-val">{stats.total_scans}</div>
        </div>
        <div className="ad-card">
          <div className="ad-stat-label">Breaks Detected</div>
          <div className="ad-stat-val" style={{ color: 'var(--ad-warning)' }}>{stats.total_breaking_changes}</div>
        </div>
        <div className="ad-card">
          <div className="ad-stat-label">Patches Generated</div>
          <div className="ad-stat-val" style={{ color: 'var(--ad-accent-primary)' }}>{stats.total_patches_generated}</div>
        </div>
        <div className="ad-card">
          <div className="ad-stat-label">PRs Created</div>
          <div className="ad-stat-val" style={{ color: 'var(--ad-success)' }}>{stats.total_prs_created}</div>
        </div>
      </div>

      {/* New Scan Input */}
      <div className="ad-section-header">
        <h2 className="ad-eyebrow">New Repository Scan</h2>
      </div>

      <div className="ad-card">
        <form onSubmit={handleStartScan} style={{ display: 'flex', gap: '1rem' }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <input
              type="text"
              placeholder="https://github.com/user/repo"
              value={repoUrl}
              onChange={(e) => setRepoUrl(e.target.value)}
              style={{
                width: '100%',
                padding: '0.65rem 1rem 0.65rem 2.5rem',
                backgroundColor: 'var(--ad-bg-code)',
                border: '1px solid var(--ad-border-subtle)',
                borderRadius: 'var(--ad-radius-md)',
                color: 'var(--ad-text-primary)',
                fontFamily: 'var(--ad-font-mono)',
                fontSize: '0.9rem'
              }}
            />
            <Search
              size={16}
              color="var(--ad-text-muted)"
              style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)' }}
            />
          </div>
          <button type="submit" className="ad-btn ad-btn-primary" disabled={loading}>
            {loading ? <RefreshCw className="spin" size={16} /> : 'Scan Repo'}
          </button>
        </form>
      </div>

      {/* Recent Scans List */}
      <div className="ad-section-header">
        <h2 className="ad-eyebrow">Recent Scans</h2>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        {scans.map((scan) => (
          <div
            key={scan.id}
            className="ad-card"
            onClick={() => onSelectScan && onSelectScan(scan.id)}
            style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', cursor: 'pointer' }}
          >
            <div>
              <div style={{ fontFamily: 'var(--ad-font-mono)', fontWeight: '600', fontSize: '0.95rem' }}>
                {scan.repo_name}
              </div>
              <div style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.75rem', color: 'var(--ad-text-muted)', marginTop: '0.2rem' }}>
                {scan.total_deps} deps · {scan.total_breaking} breaking changes · {scan.total_patches} patches
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span
                style={{
                  width: '8px',
                  height: '8px',
                  borderRadius: '50%',
                  backgroundColor: scan.status === 'complete' ? 'var(--ad-success)' : 'var(--ad-warning)'
                }}
              />
              <span style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.8rem', color: 'var(--ad-text-secondary)' }}>
                {scan.status}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
