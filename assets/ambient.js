(() => {
  const config = { desktop: 22, mobile: 10, duration: 48 / 1.3, opacity: .264, accumulation: 72, mobileAccumulation: 32, rows: 6, mobileRows: 4, hold: 140, fade: 100, desktopSize: [16, 22], mobileSize: [14, 18], spacing: 26, fps: 24, steps: 12 };
  const canvas = document.querySelector('canvas.ambient');
  if (!canvas) return;
  const context = canvas.getContext('2d');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const symbols = 'α β γ a j i P f C F E L X ∫ ∑ ∂ π ∞ Δ ∇ ω φ Ω μ ε λ'.split(' ');
  let width, height, mobile, particles = [], deposits = [], frame = 0, last = 0, visible = true, disposed = false, elapsed = 0, next = 0;
  const storageKey = 'ambient-galton-v2';
  let content;
  function save() {
    try { sessionStorage.setItem(storageKey, JSON.stringify({ particles, deposits, elapsed, next, width, height })); } catch (_) {}
  }
  function restore() {
    try {
      const state = JSON.parse(sessionStorage.getItem(storageKey));
      if (!state || !Array.isArray(state.particles) || !Array.isArray(state.deposits)) return;
      particles = state.particles.slice(0, mobile ? config.mobile : config.desktop);
      deposits = state.deposits.slice(0, mobile ? config.mobileAccumulation : config.accumulation);
      for (const p of particles) p.points = p.points.map(x => width / 2 + (x - state.width / 2) * width / state.width);
      elapsed = state.elapsed; next = state.next;
    } catch (_) {}
  }
  function glyph(symbol, x, y, angle = 0) {
    context.save(); context.translate(x, y); context.rotate(angle); context.fillText(symbol, 0, 0); context.restore();
  }
  function resize() {
    width = innerWidth; height = innerHeight; mobile = width <= 600;
    const ratio = Math.min(devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(width * ratio); canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const rect = document.querySelector('main')?.getBoundingClientRect();
    content = rect && { left: rect.left - 16, right: rect.right + 16 };
    if (particles.length || deposits.length) return;
    particles = []; deposits = []; elapsed = 0; next = 0;
    const initial = mobile ? config.mobile : config.desktop;
    for (let i = 0; i < initial; i++) { spawn(); const particle = particles[particles.length - 1]; particle.age = particle.duration * (i + 1) / (initial + 1); }
  }
  function spawn() {
    const points = [width / 2 + (Math.random() - .5) * 12];
    const stride = Math.min(width * .065, 52);
    for (let i = 0; i < config.steps; i++) points.push(points.at(-1) + (Math.random() < .5 ? -stride : stride));
    const sizes = mobile ? config.mobileSize : config.desktopSize;
    particles.push({ points, age: 0, duration: config.duration * (.85 + Math.random() * .3), symbol: symbols[Math.floor(Math.random() * symbols.length)], size: sizes[0] + Math.random() * (sizes[1] - sizes[0]) });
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
    context.fillStyle = '#F0F0FA'; context.textAlign = 'center'; context.textBaseline = 'middle';
    for (const p of particles) {
      p.age += dt;
      const progress = Math.min(p.age / p.duration, 1);
      const position = progress * config.steps, index = Math.min(Math.floor(position), config.steps - 1), t = position - index;
      const smooth = t * t * (3 - 2 * t);
      const x = p.points[index] + (p.points[index + 1] - p.points[index]) * smooth;
      const column = Math.round((p.points[p.points.length - 1] - width / 2) / config.spacing);
      const occupied = deposits.filter(d => d.column === column).map(d => d.row);
      const row = occupied.length ? Math.max(...occupied) + 1 : 0;
      const landingY = height - 18 - row * config.spacing;
      const y = 12 + progress * (landingY - 12);
      const landingBlend = Math.max(0, (progress - .85) / .15);
      const drawX = x + (width / 2 + column * config.spacing - x) * landingBlend;
      const quiet = content && x > content.left && x < content.right ? .65 : 1;
      context.globalAlpha = config.opacity * quiet * Math.min(progress * 12, 1);
      context.font = `${p.size}px Vazirmatn, serif`;
      glyph(p.symbol, drawX, y, Math.sin(progress * Math.PI * 4) * Math.PI / 18);
      if (progress === 1 && deposits.length < (mobile ? config.mobileAccumulation : config.accumulation)) {
        if (row < (mobile ? config.mobileRows : config.rows)) deposits.push({ symbol: p.symbol, size: p.size, row, column, age: 0, life: config.hold + config.fade + Math.random() * 30 });
      }
    }
    particles = particles.filter(p => p.age < p.duration);
    for (const d of deposits) {
      d.age += dt;
      context.globalAlpha = config.opacity * .7 * Math.max(0, 1 - Math.max(0, d.age - config.hold) / (d.life - config.hold));
      context.font = `${d.size}px Vazirmatn, serif`;
      glyph(d.symbol, width / 2 + d.column * config.spacing, height - 18 - d.row * config.spacing);
    }
    deposits = deposits.filter(d => d.age < d.life);
  }
  const observer = new IntersectionObserver(entries => { visible = entries[0].isIntersecting; sync(); });
  observer.observe(canvas);
  const removal = new MutationObserver(() => { if (!canvas.isConnected) cleanup(); });
  removal.observe(canvas.parentNode, { childList: true });
  function cleanup(event) {
    if (event?.persisted) { save(); stop(); return; }
    save(); disposed = true; stop(); observer.disconnect(); removal.disconnect();
    removeEventListener('resize', resize); document.removeEventListener('visibilitychange', sync);
    motion.removeEventListener('change', sync); removeEventListener('pagehide', cleanup); removeEventListener('pageshow', sync);
  }
  addEventListener('resize', resize, { passive: true }); document.addEventListener('visibilitychange', sync);
  motion.addEventListener('change', sync); addEventListener('pagehide', cleanup); addEventListener('pageshow', sync);
  resize(); restore(); sync();
})();
