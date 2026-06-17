// ── Toast notifications ───────────────────────────────────────────────────────
function showToast(msg, type = '') {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = 'toast ' + type;
  toast.textContent = msg;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = '.3s';
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// ── Sidebar toggle (mobile) ───────────────────────────────────────────────────
function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');
  if (!sidebar) return;
  sidebar.classList.toggle('open');
  overlay.classList.toggle('open');
}

// ── Landing particle effect ───────────────────────────────────────────────────
const particleContainer = document.getElementById('particles');
if (particleContainer) {
  const icons = ['⭐','🌟','✨','💫','🎯','📚','🏆','⚡','🔥','💎'];
  for (let i = 0; i < 20; i++) {
    const p = document.createElement('div');
    p.style.cssText = `
      position:absolute;font-size:${Math.random()*12+8}px;
      left:${Math.random()*100}%;top:${Math.random()*100}%;
      opacity:${Math.random()*.15+.05};
      animation:float1 ${Math.random()*4+4}s ease-in-out infinite;
      animation-delay:${Math.random()*6}s;pointer-events:none;
    `;
    p.textContent = icons[Math.floor(Math.random()*icons.length)];
    particleContainer.appendChild(p);
  }
}

// ── Role picker styling ───────────────────────────────────────────────────────
document.querySelectorAll('.role-option input').forEach(radio => {
  radio.addEventListener('change', () => {
    document.querySelectorAll('.role-card').forEach(c => c.style.borderColor = '');
  });
});

// ── Auto-dismiss level-up notification ───────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Smooth XP bar animation on load
  document.querySelectorAll('.xp-fill-lg, .xp-fill-mini').forEach(bar => {
    const w = bar.style.width;
    bar.style.width = '0%';
    setTimeout(() => { bar.style.width = w; }, 200);
  });
});
