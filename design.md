# APIDoctor — Design Specification

> **Document Version:** 1.0  
> **Last Updated:** August 2026  
> **Design Reference:** [openclaw.ai](https://openclaw.ai/) — Same visual language

---

## 1. Design Philosophy

The UI follows the **OpenClaw design language** — a dark-first, monospaced-accent, developer-tool aesthetic that feels premium, modern, and trustworthy. The design prioritizes:

1. **Dark mode by default** — with light mode toggle (sun/moon morph icon)
2. **Monospaced uppercase section headers** — small, letter-spaced, accent-colored
3. **Clean, generous whitespace** — content-rail centered, max-width constrained
4. **Code blocks as first-class citizens** — styled terminal blocks with copy buttons
5. **Subtle micro-animations** — hover states, transitions, smooth reveals
6. **Card-based information architecture** — bordered cards with hover lift effects

---

## 2. Design Tokens (CSS Custom Properties)

### 2.1 Color System

```css
/* ── Dark Theme (default) ── */
:root, [data-theme="dark"] {
  /* Backgrounds */
  --ad-bg-primary:        #0a0a0c;         /* Page background */
  --ad-bg-surface:        #111114;         /* Card/panel background */
  --ad-bg-elevated:       #18181b;         /* Elevated elements */
  --ad-bg-hover:          #1e1e22;         /* Hover states */
  --ad-bg-code:           #0d0d10;         /* Code block background */

  /* Borders */
  --ad-border-subtle:     #1e1e24;         /* Card borders */
  --ad-border-default:    #27272a;         /* Input borders */
  --ad-border-strong:     #3f3f46;         /* Focus borders */

  /* Text */
  --ad-text-primary:      #fafafa;         /* Headings, primary text */
  --ad-text-secondary:    #a1a1aa;         /* Body text, descriptions */
  --ad-text-muted:        #71717a;         /* Hints, timestamps */
  --ad-text-inverse:      #0a0a0c;         /* Text on accent buttons */

  /* Accent — Electric Cyan + Warm Amber */
  --ad-accent-primary:    #22d3ee;         /* Primary accent (cyan) */
  --ad-accent-secondary:  #f59e0b;         /* Secondary accent (amber) */
  --ad-accent-primary-dim:#22d3ee33;       /* Accent glow/bg */
  --ad-accent-gradient:   linear-gradient(135deg, #22d3ee, #06b6d4, #0891b2);

  /* Semantic */
  --ad-success:           #22c55e;
  --ad-warning:           #f59e0b;
  --ad-error:             #ef4444;
  --ad-info:              #3b82f6;

  /* Logo gradient */
  --logo-gradient-start:  #22d3ee;
  --logo-gradient-end:    #06b6d4;
}

/* ── Light Theme ── */
[data-theme="light"] {
  --ad-bg-primary:        #fafafa;
  --ad-bg-surface:        #ffffff;
  --ad-bg-elevated:       #f4f4f5;
  --ad-bg-hover:          #e4e4e7;
  --ad-bg-code:           #f4f4f5;

  --ad-border-subtle:     #e4e4e7;
  --ad-border-default:    #d4d4d8;
  --ad-border-strong:     #a1a1aa;

  --ad-text-primary:      #09090b;
  --ad-text-secondary:    #3f3f46;
  --ad-text-muted:        #71717a;
  --ad-text-inverse:      #fafafa;

  --ad-accent-primary:    #0891b2;
  --ad-accent-secondary:  #d97706;
  --ad-accent-primary-dim:#0891b222;
}
```

### 2.2 Typography

```css
:root {
  /* Font Families — matching OpenClaw's Switzer + Sentient */
  --ad-font-sans:   'Switzer', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --ad-font-mono:   'JetBrains Mono', 'Fira Code', 'SF Mono', 'Consolas', monospace;
  --ad-font-accent: 'Sentient', 'Georgia', serif;  /* Italic accent text */

  /* Font Sizes */
  --ad-text-xs:     0.75rem;    /* 12px — timestamps, badges */
  --ad-text-sm:     0.8rem;     /* ~13px — section labels, nav links */
  --ad-text-base:   0.938rem;   /* 15px — body text */
  --ad-text-lg:     1.125rem;   /* 18px — card titles */
  --ad-text-xl:     1.5rem;     /* 24px — page titles */
  --ad-text-2xl:    2rem;       /* 32px — hero subtitle */
  --ad-text-3xl:    2.75rem;    /* 44px — hero headline */
  --ad-text-4xl:    3.5rem;     /* 56px — landing hero */

  /* Font Weights */
  --ad-weight-normal:  400;
  --ad-weight-medium:  500;
  --ad-weight-semi:    600;
  --ad-weight-bold:    700;

  /* Line Heights */
  --ad-leading-tight:  1.2;
  --ad-leading-normal: 1.6;
  --ad-leading-loose:  1.8;
}
```

### 2.3 Spacing & Layout

```css
:root {
  /* Spacing Scale */
  --ad-space-1:   0.25rem;   /* 4px */
  --ad-space-2:   0.5rem;    /* 8px */
  --ad-space-3:   0.75rem;   /* 12px */
  --ad-space-4:   1rem;      /* 16px */
  --ad-space-5:   1.25rem;   /* 20px */
  --ad-space-6:   1.5rem;    /* 24px */
  --ad-space-8:   2rem;      /* 32px */
  --ad-space-10:  2.5rem;    /* 40px */
  --ad-space-12:  3rem;      /* 48px */
  --ad-space-16:  4rem;      /* 64px */
  --ad-space-20:  5rem;      /* 80px */

  /* Layout */
  --ad-content-width:    740px;   /* Main content rail (matches OpenClaw) */
  --ad-page-width:       1200px;  /* Max page width */
  --ad-sidebar-width:    260px;   /* If sidebar needed */
  --ad-topbar-height:    56px;    /* Navbar height */

  /* Border Radius */
  --ad-radius-sm:   4px;
  --ad-radius-md:   8px;
  --ad-radius-lg:   12px;
  --ad-radius-xl:   16px;
  --ad-radius-full: 9999px;

  /* Shadows */
  --ad-shadow-sm:   0 1px 2px rgba(0,0,0,0.3);
  --ad-shadow-md:   0 4px 12px rgba(0,0,0,0.25);
  --ad-shadow-lg:   0 8px 24px rgba(0,0,0,0.3);
  --ad-shadow-glow: 0 0 20px var(--ad-accent-primary-dim);
}
```

### 2.4 Animation & Transitions

```css
:root {
  /* Durations */
  --ad-duration-fast:    100ms;
  --ad-duration-ui:      200ms;   /* Standard UI transitions */
  --ad-duration-smooth:  300ms;
  --ad-duration-slow:    500ms;

  /* Easings */
  --ad-ease-out:    cubic-bezier(0.16, 1, 0.3, 1);
  --ad-ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);
  --ad-ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
}
```

---

## 3. Component Design

### 3.1 Topbar / Navigation

Matches OpenClaw's sticky topbar:

```
┌──────────────────────────────────────────────────────────────────┐
│  ◆ APIDoctor          Dashboard  Docs  GitHub          [☼/☾]   │
│  └─ logo + wordmark   └─ nav links (monospace)      └─ theme   │
└──────────────────────────────────────────────────────────────────┘
```

**Specs:**
- Height: 56px, sticky top
- Background: `var(--ad-bg-primary)` with `backdrop-filter: blur(12px)` + 80% opacity
- Bottom border: 1px `var(--ad-border-subtle)`
- Logo: SVG mark + "APIDoctor" in `--ad-font-sans` weight 600
- Nav links: `--ad-font-mono`, `--ad-text-sm`, `--ad-text-muted`, hover → `--ad-text-primary`
- Active link: `--ad-text-primary` with underline
- Theme toggle: Sun/moon morph SVG (identical to OpenClaw)
- Mobile: Hamburger menu → slide-down panel

### 3.2 Section Headers

OpenClaw's signature pattern — monospaced uppercase eyebrow labels:

```
QUICK START                                           View all →
──────────────────────────────────────────────────────────────────
```

**Specs:**
- Font: `var(--ad-font-mono)`
- Size: `var(--ad-text-sm)` (0.8rem)
- Weight: 600
- Transform: `uppercase`
- Letter-spacing: `0.1em`
- Color: `var(--ad-accent-primary)` (cyan)
- Optional right-side link: `var(--ad-text-muted)`, arrow icon, hover → `--ad-text-primary`

### 3.3 Hero Section

```
┌──────────────────────────────────────────────────────────────────┐
│                                                                  │
│                     [ASCII Art / Dither Pattern]                 │
│                     (background decorative layer)                │
│                                                                  │
│                         ◆ Logo Mark ◆                           │
│                                                                  │
│              Automated · LLM-Powered · Open Source              │
│                         (eyebrow text)                           │
│                                                                  │
│           Your dependencies break.                               │
│              We *fix* them.                                      │
│                   (headline, italic accent on "fix")             │
│                                                                  │
│    APIDoctor monitors your Python projects for breaking          │
│    API changes, generates fixes with AI, and opens PRs.         │
│                                                                  │
│            [ Get Started ]    [ Read the Docs ]                  │
│            (primary CTA)      (ghost CTA)                        │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

**Specs:**
- Background: Optional ASCII dither art (like OpenClaw's arcs) in very muted `--ad-text-muted` at 0.15 opacity
- Logo mark: SVG, 80×80px, gradient fill `var(--ad-accent-gradient)`
- Eyebrow: `--ad-font-mono`, `--ad-text-xs`, `--ad-text-muted`, dot-separated
- Headline: `--ad-font-sans`, `--ad-text-4xl` on desktop / `--ad-text-3xl` on mobile, `--ad-weight-bold`
- Italic word: `--ad-font-accent` (Sentient italic), `--ad-accent-primary`
- Description: `--ad-text-lg`, `--ad-text-secondary`, max-width 540px, centered
- CTAs:
  - Primary: `--ad-accent-primary` background, `--ad-text-inverse` text, rounded `--ad-radius-md`, padding 12px 24px
  - Ghost: transparent, 1px border `--ad-border-default`, `--ad-text-secondary`, hover → `--ad-text-primary`

### 3.4 Code Blocks

OpenClaw-style terminal code blocks with header bar:

```
┌──────────────────────────────────────────────────────────────┐
│  install                           [One-liner] [pip] [git]  │
├──────────────────────────────────────────────────────────────┤
│  # Scan a repo for breaking changes                         │
│  $ apidoctor scan https://github.com/user/repo         [⎘] │
└──────────────────────────────────────────────────────────────┘
```

**Specs:**
- Container: `--ad-bg-code`, border 1px `--ad-border-subtle`, rounded `--ad-radius-lg`
- Header: flex, `--ad-bg-surface`, border-bottom 1px `--ad-border-subtle`
  - Left: label in `--ad-font-mono --ad-text-xs --ad-text-muted`
  - Right: mode switcher buttons (tab-like, active state with `--ad-text-primary`)
- Code lines: `--ad-font-mono`, `--ad-text-sm`, `--ad-text-secondary`
- Comments: `--ad-text-muted`
- Prompt (`$`): `--ad-accent-primary`
- Copy button: icon button, right-aligned, hover → `--ad-text-primary`, click → checkmark feedback

### 3.5 Feature Cards

Grid of feature highlights:

```
┌──────────────────────────────────┐
│  🔍                              │
│  AST-Level Analysis              │
│                                  │
│  Real code understanding via     │
│  concrete syntax trees, not      │
│  fragile regex matching.         │
└──────────────────────────────────┘
```

**Specs:**
- Grid: 2 columns on desktop, 1 column on mobile
- Card: `--ad-bg-surface`, border 1px `--ad-border-subtle`, rounded `--ad-radius-lg`, padding `--ad-space-6`
- Hover: `translateY(-2px)`, `--ad-shadow-md`, border → `--ad-border-default`
- Icon: 24px, `--ad-accent-primary`
- Title: `--ad-font-sans`, `--ad-text-lg`, `--ad-weight-semi`, `--ad-text-primary`
- Description: `--ad-text-base`, `--ad-text-secondary`, `--ad-leading-normal`

### 3.6 Dashboard Stat Cards

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  Total Scans │  │  Breaking    │  │  Patches     │  │  PRs Opened  │
│     12       │  │     8        │  │     23       │  │     5        │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
```

**Specs:**
- Grid: 4 columns, gap `--ad-space-4`
- Card: `--ad-bg-surface`, border 1px `--ad-border-subtle`, rounded `--ad-radius-md`, padding `--ad-space-5`
- Label: `--ad-font-mono`, `--ad-text-xs`, uppercase, `--ad-text-muted`
- Value: `--ad-font-sans`, `--ad-text-2xl`, `--ad-weight-bold`, `--ad-text-primary`

### 3.7 Scan Row / List Item

```
┌────────────────────────────────────────────────────────────────┐
│  📦 user/ml-pipeline      3 breaks   2 PRs   ● Complete       │
└────────────────────────────────────────────────────────────────┘
```

**Specs:**
- Container: `--ad-bg-surface`, border 1px `--ad-border-subtle`, rounded `--ad-radius-md`
- Hover: `--ad-bg-hover`, cursor pointer
- Repo name: `--ad-font-mono`, `--ad-text-base`, `--ad-text-primary`
- Meta: `--ad-font-mono`, `--ad-text-xs`, `--ad-text-muted`
- Status dot: 8px circle, color based on status (green=complete, cyan=running, red=error)

### 3.8 Progress Pipeline (Live Scan)

```
  ✅ Dependency Scanner     12 deps found        3s
  ✅ Changelog Monitor      3 breaking changes   8s
  ◌  AST Analyzer           Scanning files...   ...
  ○  Patch Generator         Waiting
  ○  PR Automator            Waiting

  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░  60%
```

**Specs:**
- Each stage: flex row, icon + name + result + time
- Completed: `--ad-success` checkmark, `--ad-text-primary` name
- Running: pulsing cyan dot (CSS animation), `--ad-accent-primary` name
- Waiting: muted circle, `--ad-text-muted`
- Progress bar: `--ad-bg-elevated` track, `--ad-accent-gradient` fill, rounded `--ad-radius-full`, height 6px
- Animate fill width with CSS transition

### 3.9 Diff View (Patch Display)

```
┌──────────────────────────────────────────────────────────────┐
│  src/data_processor.py:47                         85% ████░ │
├──────────────────────────────────────────────────────────────┤
│  47  - result = df.append(new_row, ignore_index=True)       │
│  47  + result = pd.concat([df, pd.DataFrame([new_row])],    │
│       ignore_index=True)                                     │
└──────────────────────────────────────────────────────────────┘
```

**Specs:**
- Container: `--ad-bg-code`, border 1px `--ad-border-subtle`, rounded `--ad-radius-md`
- Header: file path in `--ad-font-mono --ad-text-xs`, confidence bar
- Removed lines: `background: rgba(239,68,68,0.1)`, text `#fca5a5`, `-` prefix
- Added lines: `background: rgba(34,197,94,0.1)`, text `#86efac`, `+` prefix
- Line numbers: `--ad-text-muted`, right-aligned, 3ch width

### 3.10 Buttons

**Primary:**
- Background: `var(--ad-accent-primary)`
- Text: `var(--ad-text-inverse)`
- Font: `--ad-font-sans`, `--ad-weight-semi`, `--ad-text-sm`
- Padding: 10px 20px
- Border-radius: `--ad-radius-md`
- Hover: brightness(1.1), slight scale(1.02)
- Active: brightness(0.95)

**Ghost:**
- Background: transparent
- Border: 1px `--ad-border-default`
- Text: `--ad-text-secondary`
- Hover: `--ad-bg-hover`, border `--ad-border-strong`, text `--ad-text-primary`

**Danger:**
- Background: `var(--ad-error)`
- Same pattern as primary

---

## 4. Page Layouts

### 4.1 Landing Page Layout

```
┌──────────────────────────────────────────────────────┐
│                    TOPBAR (sticky)                     │
├──────────────────────────────────────────────────────┤
│                                                       │
│                    HERO SECTION                        │
│              (full-width, art background)              │
│                                                       │
├──────────────────────────────────────────────────────┤
│          ┌────── CONTENT RAIL (740px) ──────┐        │
│          │                                   │        │
│          │  SECTION: Quick Start             │        │
│          │  (code block with tabs)           │        │
│          │                                   │        │
│          │  SECTION: How It Works            │        │
│          │  (4-step horizontal flow)         │        │
│          │                                   │        │
│          │  SECTION: Features                │        │
│          │  (2×2 card grid)                  │        │
│          │                                   │        │
│          │  SECTION: Architecture            │        │
│          │  (system diagram image)           │        │
│          │                                   │        │
│          │  SECTION: Evaluation              │        │
│          │  (metrics table)                  │        │
│          │                                   │        │
│          └───────────────────────────────────┘        │
├──────────────────────────────────────────────────────┤
│                      FOOTER                           │
└──────────────────────────────────────────────────────┘
```

### 4.2 Dashboard Layout

```
┌──────────────────────────────────────────────────────┐
│                    TOPBAR (sticky)                     │
├──────────────────────────────────────────────────────┤
│          ┌────── CONTENT RAIL (740px) ──────┐        │
│          │                                   │        │
│          │  STAT CARDS (4-col grid)          │        │
│          │                                   │        │
│          │  NEW SCAN INPUT                   │        │
│          │                                   │        │
│          │  RECENT SCANS LIST                │        │
│          │                                   │        │
│          └───────────────────────────────────┘        │
├──────────────────────────────────────────────────────┤
│                      FOOTER                           │
└──────────────────────────────────────────────────────┘
```

### 4.3 Live Scan Layout

```
┌──────────────────────────────────────────────────────┐
│                    TOPBAR (sticky)                     │
├──────────────────────────────────────────────────────┤
│          ┌────── CONTENT RAIL (740px) ──────┐        │
│          │                                   │        │
│          │  SCAN HEADER (repo, status)       │        │
│          │                                   │        │
│          │  PIPELINE PROGRESS (5 stages)     │        │
│          │                                   │        │
│          │  LIVE LOG (scrolling terminal)    │        │
│          │                                   │        │
│          └───────────────────────────────────┘        │
├──────────────────────────────────────────────────────┤
│                      FOOTER                           │
└──────────────────────────────────────────────────────┘
```

---

## 5. Responsive Breakpoints

| Breakpoint | Width | Changes |
|-----------|-------|---------|
| Desktop | ≥ 1024px | Full layout, 4-col stat grid, 2-col feature grid |
| Tablet | 768–1023px | Content rail full-width with padding, 2-col stat grid |
| Mobile | < 768px | Single column everything, hamburger nav, stacked stats |

---

## 6. Animations & Micro-Interactions

| Element | Animation | Duration |
|---------|-----------|----------|
| Page load | Fade in + slight translateY(10px→0) | 300ms |
| Card hover | translateY(-2px), shadow increase | 200ms |
| Nav link hover | Color transition | 200ms |
| Progress bar fill | Width transition | 300ms ease-out |
| Pipeline stage complete | Checkmark scale-in with spring | 400ms |
| Copy button click | Icon swap (copy→check) | 200ms, hold 1500ms |
| Theme toggle | Sun/moon SVG morph | 300ms |
| Live log lines | Slide in from bottom, fade in | 150ms |
| Scan row hover | Background color transition | 150ms |
| Button hover | Brightness + slight scale | 150ms |
| Error shake | Horizontal shake (2px, 3 cycles) | 300ms |

---

## 7. Iconography

Using **Lucide Icons** (same as OpenClaw) — open source, consistent stroke style.

| Usage | Icon | Size |
|-------|------|------|
| Scan/Search | `search` | 16-20px |
| Breaking change | `alert-triangle` | 16px |
| Success | `check-circle` | 16px |
| Error | `x-circle` | 16px |
| Running | `loader-2` (animated spin) | 16px |
| GitHub | Custom GitHub SVG | 16px |
| Copy | `copy` → `check` on click | 14px |
| External link | `arrow-up-right` | 12px |
| Arrow right | `arrow-right` | 10-12px |
| PR | `git-pull-request` | 16px |
| Code | `code` | 16px |
| Package | `package` | 16px |

---

## 8. Font Loading Strategy

```html
<!-- Preconnect for performance -->
<link rel="preconnect" href="https://api.fontshare.com">
<link rel="preconnect" href="https://cdn.fontshare.com" crossorigin>

<!-- Switzer (sans) + Sentient (italic accent) from Fontshare -->
<link href="https://api.fontshare.com/v2/css?f[]=switzer@400,500,600,700&f[]=sentient@400i&display=swap" rel="stylesheet">

<!-- JetBrains Mono for code from Google Fonts -->
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
```

---

## 9. Accessibility

| Requirement | Implementation |
|------------|----------------|
| Color contrast | All text meets WCAG AA (4.5:1 for body, 3:1 for large text) |
| Keyboard navigation | All interactive elements focusable with visible focus ring |
| Screen reader | Semantic HTML, ARIA labels on icon buttons, sr-only text |
| Reduced motion | `@media (prefers-reduced-motion: reduce)` — disable animations |
| Focus visible | Custom focus ring: 2px `--ad-accent-primary`, offset 2px |
