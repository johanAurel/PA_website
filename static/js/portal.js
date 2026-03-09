// ── Sidebar toggle (mobile) ───────────────────────────────────────────────────
const toggle  = document.getElementById('sidebarToggle');
const sidebar = document.getElementById('sidebar');
toggle?.addEventListener('click', () => sidebar?.classList.toggle('open'));

// ── Close sidebar on outside click (mobile) ───────────────────────────────────
document.addEventListener('click', e => {
  if (sidebar?.classList.contains('open') &&
      !sidebar.contains(e.target) && !toggle?.contains(e.target)) {
    sidebar.classList.remove('open');
  }
});
