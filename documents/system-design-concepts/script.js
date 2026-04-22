// Theme
const html = document.documentElement;
const btn  = document.getElementById('themeToggle');
const saved = localStorage.getItem('portal-theme') || 'dark';
html.setAttribute('data-theme', saved);
btn.textContent = saved === 'dark' ? '🌙' : '☀️';
btn?.addEventListener('click', () => {
  const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  localStorage.setItem('portal-theme', next);
  btn.textContent = next === 'dark' ? '🌙' : '☀️';
});

// Copy buttons
document.querySelectorAll('.copy-btn').forEach(b => {
  b.addEventListener('click', async () => {
    const code = b.closest('.code-block').querySelector('code');
    try {
      await navigator.clipboard.writeText(code.textContent);
      b.textContent = 'Copied!';
      b.classList.add('copied');
      setTimeout(() => { b.textContent = 'Copy'; b.classList.remove('copied'); }, 2000);
    } catch { b.textContent = 'Failed'; setTimeout(() => { b.textContent = 'Copy'; }, 2000); }
  });
});

// Active nav on scroll
const sections = document.querySelectorAll('section[id]');
const links = document.querySelectorAll('.nav-links a[href^="#"]');
sections.forEach(s =>
  new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting)
        links.forEach(l => l.classList.toggle('active', l.getAttribute('href') === `#${e.target.id}`));
    });
  }, { rootMargin: '-20% 0px -70% 0px' }).observe(s)
);
