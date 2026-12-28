// Small shared helper: renderer, sizing, and a loop that only runs while its canvas is on screen.
import * as THREE from './three.module.min.js';
export { THREE };
export const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
// Repeatable random numbers, so the scene looks the same on each visit
export const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

export function stage(canvas, { fov = 35, shadows = false, onResize } = {}) {
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }); }
  catch (e) { document.documentElement.classList.add('no-gl'); return null; }
  document.documentElement.classList.add('gl');
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, innerWidth < 760 ? 1.75 : 2));
  if (shadows) { renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; }
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, 1, .1, 200);
  const size = { w: 1, h: 1 };
  let frame = () => {}, visible = false, raf = 0, last = 0, time = 0;
  const draw = now => {
    raf = 0; const dt = clamp((now - last) / 1000 || 0, 0, .25); last = now; time += dt;
    frame(time, dt); renderer.render(scene, camera);
    if (visible && !document.hidden) raf = requestAnimationFrame(draw);
  };
  const kick = () => { if (!raf && visible && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(draw); } };
  const fit = () => {
    const b = canvas.getBoundingClientRect(); if (!b.width || !b.height) return;
    size.w = b.width; size.h = b.height;
    renderer.setSize(b.width, b.height, false); camera.aspect = b.width / b.height;
    onResize?.(size, camera); camera.updateProjectionMatrix(); renderer.render(scene, camera);
  };
  new ResizeObserver(fit).observe(canvas);
  new IntersectionObserver(e => { visible = e.at(-1).isIntersecting; kick(); }, { rootMargin: '80px' }).observe(canvas);
  document.addEventListener('visibilitychange', kick);
  return { renderer, scene, camera, size, run(f) { frame = f; fit(); kick(); } };
}
export const photo = (renderer, url) => { const t = new THREE.TextureLoader().load(url); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t; };
