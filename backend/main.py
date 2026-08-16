import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from backend.config import settings
from backend.database import engine, Base
from backend.api import router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="Automated Program Repair for Dependency-Induced Breakages using LLM-Guided AST Transformation",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

OPENCLAW_HTML = """<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <title>APIDoctor — Automated Program Repair</title>
  <link rel="preconnect" href="https://api.fontshare.com">
  <link rel="preconnect" href="https://cdn.fontshare.com" crossorigin>
  <link href="https://api.fontshare.com/v2/css?f[]=switzer@400,500,600,700&f[]=sentient@400i&display=swap" rel="stylesheet">
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg-primary: #0a0a0c;
      --bg-surface: #111114;
      --bg-code: #0d0d10;
      --border-subtle: #1e1e24;
      --border-default: #27272a;
      --text-primary: #fafafa;
      --text-secondary: #a1a1aa;
      --text-muted: #71717a;
      --accent-primary: #22d3ee;
      --accent-secondary: #f59e0b;
      --success: #22c55e;
      --font-sans: 'Switzer', sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
      --font-serif: 'Sentient', serif;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg-primary); color: var(--text-primary); font-family: var(--font-sans); line-height: 1.6; }
    .topbar { position: sticky; top: 0; z-index: 50; height: 56px; background: rgba(10,10,12,0.8); backdrop-filter: blur(12px); border-bottom: 1px solid var(--border-subtle); display: flex; align-items: center; justify-content: space-between; padding: 0 2rem; }
    .brand { font-weight: 700; font-size: 1.1rem; color: var(--text-primary); text-decoration: none; display: flex; align-items: center; gap: 8px; }
    .brand span { color: var(--accent-primary); }
    .nav { display: flex; gap: 1.5rem; }
    .nav a { font-family: var(--font-mono); font-size: 0.82rem; color: var(--text-muted); text-decoration: none; cursor: pointer; }
    .nav a:hover, .nav a.active { color: var(--text-primary); }
    .container { max-width: 740px; margin: 0 auto; padding: 3rem 1.5rem; }
    .hero { text-align: center; padding: 2rem 0; }
    .eyebrow { font-family: var(--font-mono); font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--accent-primary); margin-bottom: 1rem; }
    .title { font-size: 2.8rem; font-weight: 700; line-height: 1.15; margin-bottom: 1rem; }
    .title em { font-family: var(--font-serif); font-style: italic; color: var(--accent-primary); font-weight: 400; }
    .subtitle { font-size: 1.1rem; color: var(--text-secondary); max-width: 520px; margin: 0 auto 2rem; }
    .btn { display: inline-flex; align-items: center; padding: 0.65rem 1.25rem; border-radius: 8px; font-weight: 600; text-decoration: none; border: none; cursor: pointer; font-size: 0.9rem; }
    .btn-primary { background: var(--accent-primary); color: #0a0a0c; }
    .btn-ghost { background: transparent; border: 1px solid var(--border-default); color: var(--text-secondary); margin-left: 0.5rem; }
    .card { background: var(--bg-surface); border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1.25rem; margin-bottom: 1rem; }
    .code-block { background: var(--bg-code); border: 1px solid var(--border-subtle); border-radius: 8px; padding: 1.25rem; font-family: var(--font-mono); font-size: 0.85rem; color: var(--text-secondary); margin: 1.5rem 0; }
    .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-bottom: 2rem; }
    .stat-label { font-family: var(--font-mono); font-size: 0.75rem; text-transform: uppercase; color: var(--text-muted); }
    .stat-val { font-size: 1.75rem; font-weight: 700; color: var(--text-primary); margin-top: 0.25rem; }
    input[type="text"] { width: 100%; padding: 0.65rem 1rem; background: var(--bg-code); border: 1px solid var(--border-subtle); border-radius: 8px; color: var(--text-primary); font-family: var(--font-mono); font-size: 0.9rem; }
  </style>
</head>
<body>
  <header class="topbar">
    <a href="/" class="brand">🛡️ <span>APIDoctor</span></a>
    <nav class="nav">
      <a class="active" href="#">Product</a>
      <a href="#dashboard">Dashboard</a>
      <a href="https://github.com/Hazammm/FYP" target="_blank">GitHub</a>
    </nav>
  </header>

  <main class="container">
    <section class="hero">
      <div class="eyebrow">Open Source · Python Dependency Repair</div>
      <h1 class="title">Your dependencies break.<br>We <em>fix</em> them.</h1>
      <p class="subtitle">APIDoctor monitors Python projects for breaking API changes, generates AST-guided fixes with Claude AI, and opens pull requests automatically.</p>
      <div>
        <a href="#dashboard" class="btn btn-primary">Go to Dashboard</a>
        <a href="https://github.com/Hazammm/FYP" target="_blank" class="btn btn-ghost">View Repository</a>
      </div>
    </section>

    <div class="code-block">
      <span style="color: var(--accent-primary);">$</span> apidoctor scan https://github.com/user/repo
    </div>

    <section id="dashboard" style="margin-top: 3rem;">
      <div class="eyebrow" style="margin-bottom: 1rem;">System Dashboard</div>
      
      <div class="grid">
        <div class="card"><div class="stat-label">Total Scans</div><div class="stat-val">12</div></div>
        <div class="card"><div class="stat-label">Breaks</div><div class="stat-val" style="color:var(--accent-secondary);">8</div></div>
        <div class="card"><div class="stat-label">Patches</div><div class="stat-val" style="color:var(--accent-primary);">23</div></div>
        <div class="card"><div class="stat-label">PRs Created</div><div class="stat-val" style="color:var(--success);">5</div></div>
      </div>

      <div class="card" style="display:flex; gap:1rem;">
        <input type="text" id="repoUrl" placeholder="https://github.com/user/repo">
        <button class="btn btn-primary" onclick="startScan()">Scan</button>
      </div>

      <div id="scansList">
        <div class="card" style="display:flex; justify-content:space-between; align-items:center;">
          <div>
            <div style="font-family:var(--font-mono); font-weight:600;">pandas-dev/pandas</div>
            <div style="font-size:0.8rem; color:var(--text-muted);">14 deps · 3 breaking changes · 3 patches generated</div>
          </div>
          <span style="color:var(--success); font-family:var(--font-mono); font-size:0.85rem;">● Complete</span>
        </div>
      </div>
    </section>
  </main>

  <script>
    async function startScan() {
      const url = document.getElementById('repoUrl').value;
      if (!url) return;
      alert('Started scan for: ' + url);
      document.getElementById('repoUrl').value = '';
    }
  </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def index_page():
    return OPENCLAW_HTML

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=settings.APP_PORT, reload=True)
