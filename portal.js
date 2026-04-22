/* ─── THEME ──────────────────────────────────────────────────────────────── */
const html = document.documentElement;
const themeToggle = document.getElementById('themeToggle');
const themeLabel = themeToggle?.querySelector('.theme-label');
const themeIcon  = themeToggle?.querySelector('.theme-icon');

const saved = localStorage.getItem('portal-theme') || 'dark';
applyTheme(saved);

themeToggle?.addEventListener('click', () => {
  const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  applyTheme(next);
  localStorage.setItem('portal-theme', next);
});

function applyTheme(t) {
  html.setAttribute('data-theme', t);
  if (themeIcon)  themeIcon.textContent  = t === 'dark' ? '🌙' : '☀️';
  if (themeLabel) themeLabel.textContent = t === 'dark' ? 'Dark Mode' : 'Light Mode';
}

/* ─── MOBILE SIDEBAR ─────────────────────────────────────────────────────── */
const sidebar     = document.getElementById('sidebar');
const overlay     = document.getElementById('overlay');
const menuBtn     = document.getElementById('menuBtn');
const sidebarClose = document.getElementById('sidebarClose');

function openSidebar() {
  sidebar.classList.add('open');
  overlay.classList.add('visible');
  menuBtn?.setAttribute('aria-expanded', 'true');
  document.body.style.overflow = 'hidden';
}

function closeSidebar() {
  sidebar.classList.remove('open');
  overlay.classList.remove('visible');
  menuBtn?.setAttribute('aria-expanded', 'false');
  document.body.style.overflow = '';
}

menuBtn?.addEventListener('click', openSidebar);
sidebarClose?.addEventListener('click', closeSidebar);
overlay?.addEventListener('click', closeSidebar);

document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closeSidebar();
});

/* ─── BLOCK SOON LINKS ───────────────────────────────────────────────────── */
document.querySelectorAll('.nav-link-soon, .topic-card-soon').forEach(el => {
  el.addEventListener('click', e => e.preventDefault());
});
