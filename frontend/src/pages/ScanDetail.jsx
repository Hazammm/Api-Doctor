import React, { useState, useEffect } from 'react';
import { ArrowLeft, Terminal, AlertTriangle, CheckCircle, Code, Layers, GitPullRequest, ExternalLink } from 'lucide-react';

export function ScanDetail({ scanId, onBack }) {
  const [detail, setDetail] = useState(null);
  const [logs, setLogs] = useState([]);
  const [prInfo, setPrInfo] = useState(null);
  const [creatingPr, setCreatingPr] = useState(false);
  const [activeTab, setActiveTab] = useState('breaking'); // breaking | dependencies | logs

  const fetchDetail = async () => {
    try {
      const res = await fetch(`/api/scans/${scanId}/detail`);
      if (res.ok) {
        const data = await res.json();
        setDetail(data);
        if (data.logs) setLogs(data.logs);
      }
    } catch (err) {
      console.log('Failed to fetch scan detail');
    }
  };

  useEffect(() => {
    fetchDetail();

    // Setup WebSocket for live logs
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProtocol}//${window.location.host}/api/ws/scans/${scanId}`;
    const ws = new WebSocket(wsUrl);

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.event === 'finished') {
          fetchDetail();
        } else if (msg.message) {
          setLogs(prev => [...prev, msg]);
        }
      } catch (e) {
        console.error(e);
      }
    };

    return () => {
      ws.close();
    };
  }, [scanId]);

  const handleCreatePr = async () => {
    setCreatingPr(true);
    try {
      const res = await fetch(`/api/scans/${scanId}/create-pr`, { method: 'POST' });
      if (res.ok) {
        const prData = await res.json();
        setPrInfo(prData);
      }
    } catch (err) {
      console.error('Failed to create PR', err);
    } finally {
      setCreatingPr(false);
    }
  };

  if (!detail) {
    return (
      <div className="ad-container" style={{ textAlign: 'center', padding: '4rem 0' }}>
        <div style={{ fontFamily: 'var(--ad-font-mono)', color: 'var(--ad-text-muted)' }}>Loading scan details...</div>
      </div>
    );
  }

  const { scan, dependencies, breaking_changes } = detail;

  return (
    <div className="ad-container">
      {/* Header & Back Button */}
      <div style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <button
          onClick={onBack}
          className="ad-btn ad-btn-ghost"
          style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}
        >
          <ArrowLeft size={16} /> Back to Dashboard
        </button>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <button
            onClick={handleCreatePr}
            className="ad-btn ad-btn-primary"
            disabled={creatingPr || scan.total_patches === 0}
            style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', fontSize: '0.82rem', padding: '0.4rem 0.9rem' }}
          >
            <GitPullRequest size={15} /> {creatingPr ? 'Creating PR...' : 'Create Pull Request'}
          </button>
          <span
            style={{
              fontFamily: 'var(--ad-font-mono)',
              fontSize: '0.85rem',
              padding: '0.2rem 0.6rem',
              borderRadius: '4px',
              backgroundColor: scan.status === 'complete' ? 'rgba(34, 197, 94, 0.15)' : 'rgba(245, 158, 11, 0.15)',
              color: scan.status === 'complete' ? 'var(--ad-success)' : 'var(--ad-warning)',
            }}
          >
            ● {scan.status.toUpperCase()}
          </span>
        </div>
      </div>

      {/* PR Created Banner */}
      {prInfo && (
        <div className="ad-card" style={{ marginBottom: '1.5rem', borderLeft: '4px solid var(--ad-success)', backgroundColor: 'rgba(34, 197, 94, 0.08)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <div style={{ fontFamily: 'var(--ad-font-mono)', fontWeight: '600', color: 'var(--ad-success)', fontSize: '0.9rem' }}>
              ✓ Pull Request Created (#{prInfo.pr_number})
            </div>
            <div style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.78rem', color: 'var(--ad-text-secondary)', marginTop: '0.2rem' }}>
              Branch: <code>{prInfo.branch_name}</code> · Status: {prInfo.status}
            </div>
          </div>
          <a
            href={prInfo.pr_url}
            target="_blank"
            rel="noreferrer"
            className="ad-btn ad-btn-primary"
            style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', fontSize: '0.8rem', padding: '0.4rem 0.8rem' }}
          >
            View PR on GitHub <ExternalLink size={14} />
          </a>
        </div>
      )}

      {/* Hero Card */}
      <div className="ad-card" style={{ marginBottom: '1.5rem' }}>
        <h1 style={{ fontSize: '1.5rem', fontWeight: '700', marginBottom: '0.5rem' }}>{scan.repo_name}</h1>
        <div style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.82rem', color: 'var(--ad-text-secondary)', display: 'flex', gap: '1.5rem' }}>
          <span>Repo: <a href={scan.repo_url} target="_blank" rel="noreferrer" style={{ color: 'var(--ad-accent-primary)' }}>{scan.repo_url}</a></span>
          <span>Duration: {scan.duration_seconds ? `${scan.duration_seconds.toFixed(1)}s` : 'In progress'}</span>
        </div>
      </div>

      {/* Tabs Header */}
      <div style={{ display: 'flex', gap: '1rem', borderBottom: '1px solid var(--ad-border-subtle)', marginBottom: '1.5rem' }}>
        <button
          onClick={() => setActiveTab('breaking')}
          style={{
            background: 'none',
            border: 'none',
            borderBottom: activeTab === 'breaking' ? '2px solid var(--ad-accent-primary)' : '2px solid transparent',
            color: activeTab === 'breaking' ? 'var(--ad-text-primary)' : 'var(--ad-text-muted)',
            fontFamily: 'var(--ad-font-mono)',
            fontSize: '0.85rem',
            padding: '0.5rem 0.75rem',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px'
          }}
        >
          <AlertTriangle size={15} color="var(--ad-warning)" /> Breaking Changes ({breaking_changes.length})
        </button>

        <button
          onClick={() => setActiveTab('dependencies')}
          style={{
            background: 'none',
            border: 'none',
            borderBottom: activeTab === 'dependencies' ? '2px solid var(--ad-accent-primary)' : '2px solid transparent',
            color: activeTab === 'dependencies' ? 'var(--ad-text-primary)' : 'var(--ad-text-muted)',
            fontFamily: 'var(--ad-font-mono)',
            fontSize: '0.85rem',
            padding: '0.5rem 0.75rem',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px'
          }}
        >
          <Layers size={15} /> Dependencies ({dependencies.length})
        </button>

        <button
          onClick={() => setActiveTab('logs')}
          style={{
            background: 'none',
            border: 'none',
            borderBottom: activeTab === 'logs' ? '2px solid var(--ad-accent-primary)' : '2px solid transparent',
            color: activeTab === 'logs' ? 'var(--ad-text-primary)' : 'var(--ad-text-muted)',
            fontFamily: 'var(--ad-font-mono)',
            fontSize: '0.85rem',
            padding: '0.5rem 0.75rem',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px'
          }}
        >
          <Terminal size={15} /> Pipeline Logs ({logs.length})
        </button>
      </div>

      {/* Tab: Breaking Changes */}
      {activeTab === 'breaking' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {breaking_changes.length === 0 ? (
            <div className="ad-card" style={{ textAlign: 'center', color: 'var(--ad-text-muted)' }}>
              No breaking changes detected in this scan.
            </div>
          ) : (
            breaking_changes.map((bc) => (
              <div key={bc.id} className="ad-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
                  <div>
                    <span style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.8rem', color: 'var(--ad-accent-primary)', fontWeight: '600' }}>
                      {bc.dependency_name} ({bc.old_version} → {bc.new_version})
                    </span>
                    <h3 style={{ fontSize: '1.05rem', fontWeight: '600', marginTop: '0.2rem' }}>{bc.description}</h3>
                  </div>
                  <span style={{ fontSize: '0.75rem', fontFamily: 'var(--ad-font-mono)', padding: '2px 8px', borderRadius: '4px', backgroundColor: 'rgba(239, 68, 68, 0.15)', color: '#ef4444' }}>
                    {bc.change_type}
                  </span>
                </div>

                <div style={{ backgroundColor: 'var(--ad-bg-code)', padding: '0.75rem', borderRadius: '6px', fontFamily: 'var(--ad-font-mono)', fontSize: '0.82rem', margin: '0.75rem 0' }}>
                  <div style={{ color: '#ef4444' }}>- Old API: {bc.old_api}</div>
                  <div style={{ color: 'var(--ad-success)' }}>+ New API: {bc.new_api || 'N/A'}</div>
                </div>

                {/* Affected Locations */}
                {bc.affected_locations && bc.affected_locations.length > 0 && (
                  <div style={{ marginTop: '0.75rem', borderTop: '1px solid var(--ad-border-subtle)', paddingTop: '0.75rem' }}>
                    <div style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.78rem', color: 'var(--ad-text-muted)', marginBottom: '0.5rem' }}>
                      AFFECTED CODE LOCATIONS ({bc.affected_locations.length}):
                    </div>
                    {bc.affected_locations.map((loc) => (
                      <div key={loc.id} style={{ backgroundColor: 'rgba(255,255,255,0.03)', padding: '0.6rem 0.8rem', borderRadius: '4px', marginBottom: '0.75rem', fontFamily: 'var(--ad-font-mono)', fontSize: '0.8rem' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--ad-accent-primary)' }}>
                          <span>📄 {loc.file_path}:{loc.line_number}</span>
                          <span>Detection: {(loc.detection_confidence * 100).toFixed(0)}% ({loc.detection_method})</span>
                        </div>
                        <pre style={{ margin: '0.4rem 0 0.5rem 0', whiteSpace: 'pre-wrap', color: '#ef4444', fontSize: '0.78rem', backgroundColor: 'rgba(239, 68, 68, 0.08)', padding: '0.4rem', borderRadius: '4px' }}>
                          - Original: {loc.code_snippet}
                        </pre>

                        {/* Generated Patch */}
                        {loc.patches && loc.patches.length > 0 && (
                          <div style={{ marginTop: '0.5rem', borderLeft: '2px solid var(--ad-success)', paddingLeft: '0.6rem' }}>
                            {loc.patches.map((p) => (
                              <div key={p.id}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                  <span style={{ color: 'var(--ad-success)', fontWeight: '600', fontSize: '0.78rem' }}>
                                    ✓ Generated Fix (Confidence: {(p.confidence_score * 100).toFixed(0)}%)
                                  </span>
                                  <span style={{ fontSize: '0.72rem', color: p.syntax_valid ? 'var(--ad-success)' : 'var(--ad-warning)' }}>
                                    {p.syntax_valid ? 'Syntax Valid' : 'Syntax Warning'}
                                  </span>
                                </div>
                                <pre style={{ margin: '0.3rem 0', whiteSpace: 'pre-wrap', color: 'var(--ad-success)', fontSize: '0.78rem', backgroundColor: 'rgba(34, 197, 94, 0.08)', padding: '0.4rem', borderRadius: '4px' }}>
                                  + {p.patched_code}
                                </pre>
                                {p.explanation && (
                                  <div style={{ fontSize: '0.74rem', color: 'var(--ad-text-muted)', fontStyle: 'italic' }}>
                                    Explanation: {p.explanation}
                                  </div>
                                )}
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}

      {/* Tab: Dependencies */}
      {activeTab === 'dependencies' && (
        <div className="ad-card">
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {dependencies.map((dep) => (
              <div key={dep.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem 0', borderBottom: '1px solid var(--ad-border-subtle)' }}>
                <div>
                  <span style={{ fontFamily: 'var(--ad-font-mono)', fontWeight: '600' }}>{dep.name}</span>
                  <span style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.75rem', color: 'var(--ad-text-muted)', marginLeft: '10px' }}>
                    Pinned: {dep.pinned_version || 'None'} → Latest: {dep.latest_version || 'N/A'}
                  </span>
                </div>
                <div>
                  {dep.has_breaking_change ? (
                    <span style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.75rem', color: 'var(--ad-warning)' }}>
                      ⚠️ Breaking Change
                    </span>
                  ) : (
                    <span style={{ fontFamily: 'var(--ad-font-mono)', fontSize: '0.75rem', color: 'var(--ad-success)' }}>
                      ✓ Up to date
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tab: Logs */}
      {activeTab === 'logs' && (
        <div style={{ backgroundColor: 'var(--ad-bg-code)', border: '1px solid var(--ad-border-subtle)', borderRadius: '8px', padding: '1rem', fontFamily: 'var(--ad-font-mono)', fontSize: '0.8rem', maxHeight: '500px', overflowY: 'auto' }}>
          {logs.map((log, idx) => (
            <div key={log.id || idx} style={{ marginBottom: '0.4rem', color: log.level === 'error' ? '#ef4444' : 'var(--ad-text-secondary)' }}>
              <span style={{ color: 'var(--ad-text-muted)' }}>[{log.timestamp ? log.timestamp.split('T')[1]?.split('.')[0] || log.timestamp : ''}]</span>{' '}
              <span style={{ color: 'var(--ad-accent-primary)', fontWeight: '600' }}>[{log.stage}]</span>{' '}
              {log.message}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
