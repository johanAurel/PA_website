// ── Nav scroll effect ─────────────────────────────────────────────────────────
const nav = document.getElementById('nav');
window.addEventListener('scroll', () => {
  nav?.classList.toggle('scrolled', window.scrollY > 40);
});

// ── Mobile nav ────────────────────────────────────────────────────────────────
const burger  = document.getElementById('navBurger');
const mobileNav = document.getElementById('navMobile');
burger?.addEventListener('click', () => mobileNav?.classList.toggle('open'));

// ── Animate on scroll (simple IntersectionObserver) ───────────────────────────
const observer = new IntersectionObserver((entries) => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.classList.add('visible');
      observer.unobserve(e.target);
    }
  });
}, { threshold: 0.1 });

document.querySelectorAll('.strategy-card, .value-card, .pillar, .article-card')
  .forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(el);
  });

document.addEventListener('animationend', () => {});
document.querySelectorAll('.visible').forEach(el => {
  el.style.opacity = '1';
  el.style.transform = 'translateY(0)';
});

// Patch observer to apply styles on trigger
const _orig = IntersectionObserver.prototype.observe;
IntersectionObserver.prototype.observe = function(el) {
  _orig.call(this, el);
};
const obs2 = new IntersectionObserver((entries) => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.style.opacity = '1';
      e.target.style.transform = 'translateY(0)';
    }
  });
}, { threshold: 0.1 });
document.querySelectorAll('.strategy-card, .value-card, .pillar, .article-card')
  .forEach(el => obs2.observe(el));
