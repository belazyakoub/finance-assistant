"""FinPilot motion system.

Visual-only motion: short CSS entrances and a conservative count-up enhancement.
All animations respect prefers-reduced-motion and fail closed when JS injection is unavailable.
"""
from __future__ import annotations

import streamlit as st

MOTION_CSS = r"""
@keyframes fp-enter {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes fp-soft-glow {
  0%, 100% { box-shadow: 0 0 0 0 rgba(113,134,74,0); }
  50%      { box-shadow: 0 0 0 3px rgba(113,134,74,.10); }
}
/* Main page arrival; deliberately short because Streamlit reruns frequently. */
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
  animation: fp-enter 260ms cubic-bezier(.2,.7,.2,1) both;
}
.fp-card {
  animation: fp-enter 260ms cubic-bezier(.2,.7,.2,1) both;
  transition: transform 160ms ease-out, box-shadow 160ms ease-out, border-color 160ms ease-out;
}
.fp-grid .fp-card:nth-child(1) { animation-delay: 30ms; }
.fp-grid .fp-card:nth-child(2) { animation-delay: 65ms; }
.fp-grid .fp-card:nth-child(3) { animation-delay: 100ms; }
.fp-grid .fp-card:nth-child(4) { animation-delay: 135ms; }
.fp-grid .fp-card:nth-child(5) { animation-delay: 170ms; }
.fp-grid .fp-card:nth-child(6) { animation-delay: 205ms; }
.fp-card:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(10,25,45,.12); }
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stDataEditor"] {
  animation: fp-enter 280ms ease-out both;
}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
  transition: transform 150ms ease-out, background-color 150ms ease-out, border-color 150ms ease-out;
}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover { transform: translateX(3px); }
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
  position: relative;
}
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
  transition: transform 140ms ease-out, box-shadow 140ms ease-out, background-color 140ms ease-out;
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
  transform: translateY(-1px);
}
.stButton > button:active, .stDownloadButton > button:active, [data-testid="stFormSubmitButton"] > button:active {
  transform: translateY(0) scale(.985);
}
[data-testid="stChatMessage"] { animation: fp-enter 220ms ease-out both; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
  border-left-color: #71864A;
}
[data-testid="stStatusWidget"] { border-radius: 12px; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: .01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: .01ms !important;
    scroll-behavior: auto !important;
  }
  .fp-card:hover, [data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover,
  .stButton > button:hover { transform: none !important; }
}
"""

COUNT_UP_JS = r"""
(() => {
  if (window.__finpilotCountUpInstalled) return;
  window.__finpilotCountUpInstalled = true;
  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;

  const parse = (raw) => {
    const text = (raw || '').trim();
    // Deliberately accept only simple FinPilot KPI formats; leave all other text untouched.
    const m = text.match(/^([+-]?)((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(\s*(?:DZD|%|x))?$/);
    if (!m) return null;
    const value = Number(m[1] + m[2].replace(/,/g, ''));
    if (!Number.isFinite(value)) return null;
    return { value, original: text, decimals: (m[2].split('.')[1] || '').length,
      prefix: m[1], suffix: m[3] || '', grouped: m[2].includes(',') };
  };
  const format = (n, spec) => {
    const fixed = Math.abs(n).toFixed(spec.decimals);
    let parts = fixed.split('.');
    if (spec.grouped) parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    const sign = n < 0 ? '-' : (spec.prefix === '+' ? '+' : '');
    return sign + parts.join('.') + spec.suffix;
  };
  const animate = (el) => {
    if (!el || el.dataset.fpCountBusy === '1') return;
    const raw = (el.innerText || el.textContent || '').trim();
    if (!raw || el.dataset.fpCountOriginal === raw) return;
    const spec = parse(raw);
    if (!spec) return;
    const previous = el.dataset.fpCountValue;
    el.dataset.fpCountOriginal = raw;
    el.dataset.fpCountValue = raw;
    if (previous === undefined) {
      // First appearance: animate from zero only for KPI values, not arbitrary metric labels.
      if (!el.matches('.fp-value, [data-testid="stMetricValue"]')) return;
    }
    const start = previous !== undefined && parse(previous) ? parse(previous).value : 0;
    const duration = 700;
    const began = performance.now();
    el.dataset.fpCountBusy = '1';
    const tick = (now) => {
      const t = Math.min(1, (now - began) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      el.textContent = t >= 1 ? spec.original : format(start + (spec.value - start) * eased, spec);
      if (t < 1) requestAnimationFrame(tick);
      else { el.textContent = spec.original; delete el.dataset.fpCountBusy; }
    };
    requestAnimationFrame(tick);
  };
  const scan = (root) => {
    if (root.nodeType === 1 && root.matches('.fp-value, [data-testid="stMetricValue"]')) animate(root);
    if (root.querySelectorAll) root.querySelectorAll('.fp-value, [data-testid="stMetricValue"]').forEach(animate);
  };
  scan(document);
  const observer = new MutationObserver((records) => records.forEach((r) => {
    r.addedNodes.forEach((node) => { if (node.nodeType === 1) scan(node); });
    if (r.type === 'characterData' && r.target.parentElement) animate(r.target.parentElement);
  }));
  observer.observe(document.body, { childList: true, subtree: true, characterData: true });
})();
"""

def apply_motion() -> None:
    """Install motion CSS and best-effort count-up without making JS a dependency."""
    st.markdown(f"<style>{MOTION_CSS}</style>", unsafe_allow_html=True)
    html = getattr(st, "html", None)
    if html is not None:
        try:
            html(f"<script>{COUNT_UP_JS}</script>", unsafe_allow_html_javascript=True)
        except (TypeError, AttributeError, RuntimeError):
            # CSS motion remains fully functional on Streamlit versions without JS support.
            pass
