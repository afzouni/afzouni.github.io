(() => {
  const config = { desktop: 30, mobile: 12, duration: 48, opacity: .16, contentOpacity: .45, fontSize: 12, fps: 24 };
  const canvas = document.querySelector('canvas.ambient');
  if (!canvas) return;
  const context = canvas.getContext('2d');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const symbols = [...'∫∑∂π∞Δ∇ωφΩμελ'];
  let width, height, mobile, particles = [], frame = 0, last = 0, visible = true, disposed = false, elapsed = 0, next = 0;
  let content;
  function resize() {
    width = innerWidth; height = innerHeight; mobile = width <= 600;
    const ratio = Math.min(devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(width * ratio); canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const rect = document.querySelector('main')?.getBoundingClientRect();
    content = rect && { left: rect.left - 16, right: rect.right + 16 };
    particles = []; elapsed = 0; next = 0;
    const initial = mobile ? config.mobile : config.desktop;
    for (let i = 0; i < initial; i++) { spawn(); const particle = particles[particles.length - 1]; particle.age = particle.duration * (i + 1) / (initial + 1); }
  }
  function spawn() {
    particles.push({ x: 12 + Math.random() * Math.max(0, width - 24), age: 0, duration: config.duration * (.8 + Math.random() * .4), symbol: symbols[Math.floor(Math.random() * symbols.length)] });
  }

  function stop() { cancelAnimationFrame(frame); frame = 0; last = 0; }
  function sync() {
    stop();
    if (!disposed && !document.hidden && visible && !motion.matches) frame = requestAnimationFrame(draw);
    if (motion.matches) context.clearRect(0, 0, width, height);
  }
  function draw(now) {
    frame = requestAnimationFrame(draw);
    if (last && now - last < 1000 / config.fps) return;
    const dt = last ? Math.min((now - last) / 1000, .15) : 0;
    last = now; elapsed += dt;
    const limit = mobile ? config.mobile : config.desktop;
    if (elapsed >= next && particles.length < limit) { spawn(); next = elapsed + config.duration / limit; }
    context.clearRect(0, 0, width, height);
    context.fillStyle = '#F0F0FA'; context.font = `${config.fontSize}px Vazirmatn, serif`;
    for (const p of particles) {
      p.age += dt;
      const progress = Math.min(p.age / p.duration, 1);
      const y = progress * (height + 24) - 12;
      const quiet = content && p.x > content.left && p.x < content.right ? config.contentOpacity : 1;
      const fade = Math.min(progress * 10, (1 - progress) * 10, 1);
      context.globalAlpha = config.opacity * quiet * fade;
      context.fillText(p.symbol, p.x, y);
    }
    particles = particles.filter(p => p.age < p.duration);
  }

  const observer = new IntersectionObserver(entries => { visible = entries[0].isIntersecting; sync(); });
  observer.observe(canvas);
  const removal = new MutationObserver(() => { if (!canvas.isConnected) cleanup(); });
  removal.observe(canvas.parentNode, { childList: true });
  function cleanup() {
    disposed = true; stop(); observer.disconnect(); removal.disconnect();
    removeEventListener('resize', resize); document.removeEventListener('visibilitychange', sync);
    motion.removeEventListener('change', sync); removeEventListener('pagehide', cleanup);
  }
  addEventListener('resize', resize, { passive: true }); document.addEventListener('visibilitychange', sync);
  motion.addEventListener('change', sync); addEventListener('pagehide', cleanup, { once: true });
  resize(); sync();
})();
