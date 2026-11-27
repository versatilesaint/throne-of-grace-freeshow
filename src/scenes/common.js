// Shared helpers for all Throne of Grace scenes.
// Every scene exposes window.renderAt(t) — a pure function of time (seconds) —
// so the renderer can capture frames deterministically.

export const BRAND = {
  green: "#0f8a3c",
  greenDeep: "#063d1c",
  greenDark: "#031f0f",
  gold: "#f3c44a",
  goldDeep: "#b8860b",
  navy: "#1b2a8f",
  navyDeep: "#0a1250",
  red: "#e3141b",
  white: "#ffffff",
};

// logo.png is 1614 x 874 (trimmed). Crown tip sits around (949, 60).
export const LOGO = { src: "../assets/logo.png", w: 1614, h: 874, crown: { x: 949, y: 70 } };

export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, p) => a + (b - a) * p;
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const ease = {
  inOut: (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
  out: (p) => 1 - Math.pow(1 - p, 3),
  in: (p) => p * p * p,
  outExpo: (p) => (p === 1 ? 1 : 1 - Math.pow(2, -10 * p)),
  outBack: (p) => {
    const c1 = 1.9, c3 = c1 + 1;
    return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2);
  },
  inBack: (p) => {
    const c1 = 1.9, c3 = c1 + 1;
    return c3 * p * p * p - c1 * p * p;
  },
};

export function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let r = Math.imul(s ^ (s >>> 15), 1 | s);
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}

export function el(tag, cls, parent, style = {}) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  Object.assign(e.style, style);
  if (parent) parent.appendChild(e);
  return e;
}

/**
 * Extruded 3D logo built from stacked layers.
 * Returns { root, set({ rx, ry, rz, x, y, z, scale, opacity, sheen }) }.
 * `sheen` is 0..1 progress of a light sweep across the face (or -1 for none).
 */
export function makeLogo3D(parent, { width = 900, depth = 34, layers = 22, src = LOGO.src } = {}) {
  const h = (width * LOGO.h) / LOGO.w;
  const root = el("div", "logo3d", parent, {
    position: "absolute", left: "0", top: "0", width: width + "px", height: h + "px",
    transformStyle: "preserve-3d", willChange: "transform",
  });
  const img = (z, filter, extra = {}) => {
    const i = el("img", "", root, {
      position: "absolute", inset: "0", width: "100%", height: "100%",
      transform: `translateZ(${z}px)`, filter, ...extra,
    });
    i.src = src;
    return i;
  };
  // back face (reads correctly when spun 180°)
  img(-depth, "brightness(0.9)", { transform: `translateZ(${-depth}px) rotateY(180deg)`, backfaceVisibility: "hidden" });
  // extrusion layers: dark gold/green core gives a "minted plaque" edge
  // Two sets, each visible only from its own side, so the silhouettes always match the
  // face the viewer sees (otherwise mirrored layers peek out when the logo spins round).
  for (let i = layers - 1; i >= 1; i--) {
    const z = -depth + (depth * i) / layers;
    const k = i / layers;
    const filter = `brightness(${0.28 + 0.25 * k}) sepia(0.85) saturate(2.2) hue-rotate(${-10 + 70 * (1 - k)}deg)`;
    img(z, filter, { backfaceVisibility: "hidden" });
    const kb = 1 - k;
    img(z, `brightness(${0.28 + 0.25 * kb}) sepia(0.85) saturate(2.2) hue-rotate(${-10 + 70 * k}deg)`,
      { transform: `translateZ(${z}px) rotateY(180deg)`, backfaceVisibility: "hidden" });
  }
  const front = img(0.5, "none", { backfaceVisibility: "hidden" });
  // sheen sweep, masked to the logo's alpha
  const sheen = el("div", "", root, {
    position: "absolute", inset: "0", transform: "translateZ(1px)", backfaceVisibility: "hidden",
    WebkitMaskImage: `url(${src})`, WebkitMaskSize: "100% 100%", maskImage: `url(${src})`, maskSize: "100% 100%",
    background: "linear-gradient(105deg, transparent 0%, transparent 40%, rgba(255,255,255,0.0) 42%, rgba(255,250,220,0.85) 50%, rgba(255,255,255,0) 58%, transparent 100%)",
    backgroundSize: "300% 100%", opacity: "0",
  });
  const set = ({ rx = 0, ry = 0, rz = 0, x = 0, y = 0, z = 0, scale = 1, opacity = 1, sheen: s = -1 } = {}) => {
    root.style.transform = `translate3d(${x - width / 2}px, ${y - h / 2}px, ${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg) scale(${scale})`;
    root.style.opacity = opacity;
    if (s < 0 || s > 1) sheen.style.opacity = "0";
    else {
      sheen.style.opacity = "1";
      sheen.style.backgroundPosition = `${lerp(100, 0, s) * 1.0}% 0`;
    }
  };
  return { root, set, width, height: h, front };
}

/** Four-point star lens glint. */
export function makeGlint(parent, size = 260) {
  const g = el("div", "", parent, { position: "absolute", width: size + "px", height: size + "px", left: 0, top: 0, pointerEvents: "none", mixBlendMode: "normal" });
  g.innerHTML = `<svg viewBox="-50 -50 100 100" width="100%" height="100%">
    <defs><radialGradient id="gg${size}"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#fff6c8" stop-opacity=".9"/><stop offset="1" stop-color="#f3c44a" stop-opacity="0"/></radialGradient></defs>
    <circle r="18" fill="url(#gg${size})"/>
    <path d="M0-50 L3-3 L50 0 L3 3 L0 50 L-3 3 L-50 0 L-3-3Z" fill="#fffbe6"/>
    <path d="M0-26 L1.5-1.5 L26 0 L1.5 1.5 L0 26 L-1.5 1.5 L-26 0 L-1.5-1.5Z" fill="#fff" transform="rotate(45)" opacity=".7"/></svg>`;
  const set = (x, y, p, rot = 0) => {
    const s = Math.sin(clamp(p) * Math.PI);
    g.style.transform = `translate(${x - size / 2}px, ${y - size / 2}px) rotate(${rot}deg) scale(${s})`;
    g.style.opacity = s;
  };
  return { set };
}

/** Gold sparkle particle field drawn on a canvas. */
export function makeSparks(parent, w, h, count = 90, seed = 7) {
  const c = el("canvas", "", parent, { position: "absolute", left: 0, top: 0, width: w + "px", height: h + "px", pointerEvents: "none" });
  c.width = w; c.height = h;
  const ctx = c.getContext("2d");
  const r = rng(seed);
  const parts = Array.from({ length: count }, () => ({
    a: r() * Math.PI * 2, sp: 0.35 + r() * 0.9, size: 1.5 + r() * 4.5, delay: r() * 0.35, tw: r() * 10, hue: r(),
  }));
  // burst: particles fly out from (cx,cy) over progress p (0..1); field: fade factor
  const burst = (cx, cy, p, radius = 900, alpha = 1) => {
    ctx.clearRect(0, 0, w, h);
    if (p <= 0 || p >= 1 || alpha <= 0) return;
    for (const q of parts) {
      const lp = clamp((p - q.delay) / (1 - q.delay));
      if (lp <= 0) continue;
      const d = ease.outExpo(lp) * radius * q.sp;
      const x = cx + Math.cos(q.a) * d, y = cy + Math.sin(q.a) * d + lp * lp * 120;
      const o = (1 - lp) * alpha;
      drawSpark(ctx, x, y, q.size * (1.2 - lp * 0.6), o, q.hue);
    }
  };
  // drifting field, seamless over `period` seconds
  const drift = (t, period, alpha = 1) => {
    ctx.clearRect(0, 0, w, h);
    for (let i = 0; i < parts.length; i++) {
      const q = parts[i];
      const ph = (t / period + q.delay * 3 + i / parts.length) % 1;
      const x = (Math.cos(q.a) * 0.5 + 0.5) * w + Math.sin((t / period) * Math.PI * 2 + q.tw) * 30;
      const y = h - ph * (h + 40) + 20;
      const tw = 0.5 + 0.5 * Math.sin((t / period) * Math.PI * 2 * 3 + q.tw);
      const edge = Math.sin(ph * Math.PI);
      drawSpark(ctx, x, y, q.size * 0.8, alpha * edge * (0.35 + 0.65 * tw), q.hue);
    }
  };
  return { burst, drift, canvas: c };
}

function drawSpark(ctx, x, y, s, o, hue) {
  if (o <= 0.01) return;
  const g = ctx.createRadialGradient(x, y, 0, x, y, s * 4);
  const col = hue > 0.8 ? "255,255,255" : hue > 0.4 ? "255,226,140" : "243,196,74";
  g.addColorStop(0, `rgba(255,255,240,${o})`);
  g.addColorStop(0.3, `rgba(${col},${o * 0.7})`);
  g.addColorStop(1, `rgba(${col},0)`);
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(x, y, s * 4, 0, Math.PI * 2); ctx.fill();
}

/** Rotating conic light rays. */
export function makeRays(parent, size = 2600, color = "255,220,120") {
  // Drawn once on a canvas (smooth, anti-aliased); animated with CSS rotate/scale.
  // 24 rays, one every 15°, so any rotation that is a multiple of 15° loops seamlessly.
  const res = Math.min(size, 1800);
  const r = el("canvas", "", parent, {
    position: "absolute", width: size + "px", height: size + "px", left: 0, top: 0, pointerEvents: "none",
  });
  r.width = r.height = res;
  const ctx = r.getContext("2d");
  const c = res / 2, R = res / 2;
  const grad = ctx.createRadialGradient(c, c, 0, c, c, R);
  grad.addColorStop(0, `rgba(${color},0.65)`);
  grad.addColorStop(0.25, `rgba(${color},0.4)`);
  grad.addColorStop(0.6, `rgba(${color},0.12)`);
  grad.addColorStop(1, `rgba(${color},0)`);
  ctx.fillStyle = grad;
  ctx.filter = `blur(${res / 400}px)`;
  for (let i = 0; i < 24; i++) {
    const a = (i * 15 * Math.PI) / 180, half = (2.6 * Math.PI) / 180;
    ctx.beginPath();
    ctx.moveTo(c, c);
    ctx.arc(c, c, R, a - half, a + half);
    ctx.closePath();
    ctx.fill();
  }
  const set = (cx, cy, rot, scale, opacity) => {
    r.style.transform = `translate(${cx - size / 2}px, ${cy - size / 2}px) rotate(${rot}deg) scale(${scale})`;
    r.style.opacity = opacity;
  };
  return { set };
}

/** Swooping brand ribbon (SVG) that "draws" itself. */
export function makeRibbon(parent, w, h, { color, colorHi, width = 60, path, glow = true }) {
  const id = "rb" + Math.random().toString(36).slice(2, 8);
  const wrap = el("div", "", parent, { position: "absolute", left: 0, top: 0, width: w + "px", height: h + "px", pointerEvents: "none" });
  wrap.innerHTML = `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">
    <defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="${colorHi}"/><stop offset=".45" stop-color="${color}"/><stop offset="1" stop-color="${color}" stop-opacity=".85"/></linearGradient>
      ${glow ? `<filter id="${id}f" x="-10%" y="-50%" width="120%" height="200%"><feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#000" flood-opacity=".45"/></filter>` : ""}</defs>
    <path d="${path}" fill="none" stroke="url(#${id})" stroke-width="${width}" stroke-linecap="round" ${glow ? `filter="url(#${id}f)"` : ""}/>
    <path d="${path}" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="${width * 0.12}" stroke-linecap="round" transform="translate(0,${-width * 0.28})"/></svg>`;
  const paths = wrap.querySelectorAll("path");
  const len = paths[0].getTotalLength();
  paths.forEach((p) => { p.style.strokeDasharray = `${len} ${len}`; });
  const set = (p, tail = 0) => {
    // p: head progress 0..1, tail: tail progress 0..1 (for exit)
    paths.forEach((pp) => {
      pp.style.strokeDasharray = `${Math.max(0, (p - tail)) * len} ${len * 2}`;
      pp.style.strokeDashoffset = `${-tail * len}`;
    });
  };
  return { set, wrap };
}

export function ready() {
  const imgs = [...document.images];
  return Promise.all([document.fonts.ready, ...imgs.map((i) => (i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; })))]);
}
