// Design B: one line carries a product from inside the company, through the single contact point, out to the city.
import { THREE, stage, reduced, clamp, lerp, ease, smooth, photo } from './stage.js';
const $ = id => document.getElementById(id);
const hd = () => $('hd').classList.toggle('solid', scrollY > $('trip').offsetHeight - innerHeight * 1.05);
addEventListener('scroll', hd, { passive: true }); hd();

let narrow = false;
const s = stage($('gl'), { fov: 34, onResize: ({ w, h }) => { narrow = w / h < .95; } });
if (s) {
  const { scene, camera, renderer } = s;
  scene.background = new THREE.Color('#0c1a33');
  scene.add(new THREE.HemisphereLight('#cfe0ff', '#1b2c4d', 1.5));
  const key = new THREE.DirectionalLight('#ffffff', 2.4); key.position.set(3, 6, 9); scene.add(key);
  const V = (x, y, z) => new THREE.Vector3(x, y, z);

  /* ---- The street behind everything ---- */
  const street = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: photo(renderer, 'assets/img/b1.webp'), color: '#8f9dbb', toneMapped: false }));
  const streetT = street.material.map; streetT.wrapS = THREE.MirroredRepeatWrapping; scene.add(street); const dayC = new THREE.Color('#9aa8c6'), dimC = new THREE.Color('#2a3650'), dir = new THREE.Vector3();

  /* ---- Four photo slabs ---- */
  const W = 4.7, H = 3.9, FL = -2.35;
  const rounded = (w, h, r, d) => { const p = new THREE.Shape(), x = -w / 2, y = -h / 2; p.moveTo(x + r, y).lineTo(x + w - r, y).quadraticCurveTo(x + w, y, x + w, y + r).lineTo(x + w, y + h - r).quadraticCurveTo(x + w, y + h, x + w - r, y + h).lineTo(x + r, y + h).quadraticCurveTo(x, y + h, x, y + h - r).lineTo(x, y + r).quadraticCurveTo(x, y, x + r, y); const g = new THREE.ExtrudeGeometry(p, { depth: d, bevelEnabled: false, curveSegments: 6 }); g.translate(0, 0, -d); return g; };
  const slabG = rounded(W, H, .16, .34), pos = slabG.attributes.position, uv = slabG.attributes.uv;
  for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / W + .5, pos.getY(i) / H + .5);
  const S = [
    { img: 'b2', p: [-9.7, 0, 2.6], ry: .52, c: '#2a6fd6', off: .2 },
    { img: 'b3', p: [-5.1, 0, -.5], ry: .3, c: '#2a6fd6', off: .08 },
    { img: 'b4', p: [5.1, 0, -.5], ry: -.3, c: '#d4602a', off: .1 },
    { img: 'b5', p: [9.7, 0, 2.6], ry: -.52, c: '#d4602a', off: .1 }
  ];
  const world = new THREE.Group(), under = new THREE.Group(); scene.add(world, under);
  S.forEach(o => {
    const t = photo(renderer, `assets/img/${o.img}.webp`), k = (W / H) / 1.5; t.repeat.set(k, 1); t.offset.set(o.off, 0);
    const face = op => new THREE.MeshBasicMaterial({ map: t, toneMapped: false, transparent: op < 1, opacity: op }), side = op => new THREE.MeshBasicMaterial({ color: o.c, transparent: op < 1, opacity: op });
    const m = new THREE.Mesh(slabG, [face(1), side(1)]); o.m = m; o.c = new THREE.Color(o.c); m.position.set(...o.p); m.rotation.y = o.ry; world.add(m); o.lit = 1;
    const r = new THREE.Mesh(slabG, [face(.2), side(.2)]); r.position.set(o.p[0], 2 * FL - o.p[1], o.p[2]); r.rotation.y = o.ry; r.scale.y = -1; under.add(r);
    o.n = V(Math.sin(o.ry), 0, Math.cos(o.ry)); o.x = V(Math.cos(o.ry), 0, -Math.sin(o.ry)); o.v = V(...o.p);
  });

  /* ---- The contact point: the mark itself, in its own proportions (60 : 8) ---- */
  const U = 3.7 / 128, tileG = rounded(60 * U, 60 * U, 6 * U, .5), hub = new THREE.Group();
  const white = new THREE.MeshStandardMaterial({ color: '#dfe8f6', emissive: '#c9d8f2', emissiveIntensity: .1, roughness: .6 }), leafM = new THREE.MeshStandardMaterial({ color: '#5fbf84', emissive: '#5fbf84', emissiveIntensity: .15, roughness: .5 });
  [[-34, 34], [-34, -34], [34, -34]].forEach(([x, y]) => { const m = new THREE.Mesh(tileG, white); m.position.set(x * U, y * U, .25); hub.add(m); });
  const lf = new THREE.Shape(); lf.moveTo(4 * U, 4 * U); lf.quadraticCurveTo(4 * U, 64 * U, 64 * U, 64 * U); lf.quadraticCurveTo(64 * U, 4 * U, 4 * U, 4 * U);
  const lg = new THREE.ExtrudeGeometry(lf, { depth: .5, bevelEnabled: false, curveSegments: 20 }); lg.translate(0, 0, -.25); hub.add(new THREE.Mesh(lg, leafM));
  hub.position.set(0, .05, -1.4); world.add(hub);
  const hub2 = hub.clone(true); hub2.traverse(m => { if (m.isMesh) { m.material = m.material.clone(); m.material.transparent = true; m.material.opacity = .16; } }); hub2.scale.y = -1; hub2.position.y = 2 * FL - .05; under.add(hub2);

  /* ---- The line. It runs in front of each photo and through the gap in the mark ---- */
  const at = (o, u, y, d) => o.v.clone().addScaledVector(o.x, u).addScaledVector(o.n, d).setY(y);
  const path = new THREE.CatmullRomCurve3([
    V(-17, -1.2, 8), at(S[0], -2.7, -1.75, .9), at(S[0], .2, -1.72, .75), at(S[0], 2.6, -1.35, .6), at(S[1], -1, -1.72, .7), at(S[1], 2, -1.2, .7), V(-2.35, .05, -1.35), V(0, .05, -1.4), V(2.35, .05, -1.35),
    at(S[2], -2, -1.2, .7), at(S[2], 1, -1.72, .7), at(S[3], -2.6, -1.35, .6), at(S[3], -.2, -1.72, .75), at(S[3], 2.7, -1.75, .9), V(17, -1.2, 8)
  ], false, 'centripetal');
  const lineM = (op, add) => new THREE.ShaderMaterial({ transparent: true, depthWrite: !add, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { h: { value: 0 }, o: { value: op } },
    vertexShader: 'varying vec2 u; varying float f; void main(){ u=uv; vec4 p=modelViewMatrix*vec4(position,1.); f=abs(dot(normalize(normalMatrix*normal),normalize(-p.xyz))); gl_Position=projectionMatrix*p; }',
    fragmentShader: `uniform float h,o; varying vec2 u; varying float f; void main(){ if(u.x>h) discard; vec3 c=mix(vec3(.36,.64,1.),vec3(1.,.5,.24),smoothstep(.485,.515,u.x)); float a=${add ? 'o*f*f*f' : 'o'}; gl_FragColor=vec4(${add ? 'c' : 'mix(c,vec3(1.),.22)'},a); }` });
  const core = lineM(1, false), glow = lineM(.42, true);
  world.add(new THREE.Mesh(new THREE.TubeGeometry(path, 500, .045, 8), core), new THREE.Mesh(new THREE.TubeGeometry(path, 400, .17, 14), glow));

  /* ---- The product ---- */
  const box = new THREE.Group(), org = new THREE.MeshStandardMaterial({ color: '#e8672b', emissive: '#d4602a', emissiveIntensity: .35, roughness: .7 });
  box.add(new THREE.Mesh(new THREE.BoxGeometry(.42, .52, .3), org), new THREE.Mesh(new THREE.BoxGeometry(.43, .07, .31), new THREE.MeshStandardMaterial({ color: '#fff', emissive: '#fff', emissiveIntensity: .3 }))); world.add(box);

  /* ---- Camera stops ---- */
  const near = (o, side) => () => { const d = narrow ? 11.5 : 8.6, sh = narrow ? 0 : side * 2.25, look = o.v.clone().addScaledVector(o.x, -sh).setY(narrow ? -1.75 : -.15); return [look.clone().addScaledVector(o.n, d).add(V(0, .25, 0)), look]; };
  const K = [
    () => { const z = narrow ? 31 : 19.5; return [V(0, .7, z), V(0, narrow ? .2 : 1.2, 0)]; },
    near(S[0], 1), near(S[1], 1),
    () => [V(2.4, 1, narrow ? 13 : 9.4), V(0, narrow ? -.9 : -.62, -1.4)],
    near(S[2], -1), near(S[3], -1),
    () => { const z = narrow ? 30 : 22; return [V(0, 2.4, z), V(0, .9, 0)]; }
  ];
  const HEAD = [.045, .197, .335, .5, .665, .803, .955]; // where the product is at each stop
  const tan = V(0, 0, 0); let u = 0, mx = 0, my = 0, cx = 0, cy = 0;
  if (!reduced) addEventListener('pointermove', e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; }, { passive: true });
  s.run((time, dt) => {
    const r = $('trip').getBoundingClientRect(), want = clamp(-r.top / innerHeight, 0, K.length - 1);
    u = reduced ? want : lerp(u, want, 1 - Math.pow(.0009, dt)); if (Math.abs(u - want) < .0005) u = want;
    const i = Math.min(K.length - 2, Math.floor(u)), t = smooth(.16, .84, u - i), a = K[i](), b = K[i + 1]();
    cx = lerp(cx, mx, .04); cy = lerp(cy, my, .04);
    camera.position.lerpVectors(a[0], b[0], t); camera.position.x += cx * 1.1; camera.position.y -= cy * .5;
    const look = a[1].lerp(b[1], t); camera.lookAt(look);
    // Only the photo being talked about is lit; the others step back
    S.forEach((o, n) => { const st = [1, 2, 4, 5][n], f = j => j === 0 || j === 6 ? 1 : j === 3 ? .55 : j === st ? 1 : .045, k = lerp(f(i), f(i + 1), t); o.m.material[0].color.setScalar(k); o.m.material[1].color.copy(o.c).multiplyScalar(k); });
    const far = lerp(i === 0 ? 1 : i === 3 ? .45 : 0, i + 1 === 6 ? 1 : i + 1 === 3 ? .45 : 0, t);
    street.material.color.lerpColors(dimC, dayC, far); camera.getWorldDirection(dir); camera.updateMatrixWorld();
    const D = 46, vh = 2 * D * Math.tan(17 * Math.PI / 180) * 1.12, vw = Math.max(vh * camera.aspect, vh * 1.5); street.scale.set(vw, vw / 1.5, 1);
    street.position.copy(camera.position).addScaledVector(dir, D); street.quaternion.copy(camera.quaternion); streetT.offset.x = -dir.x * .18;
    core.uniforms.h.value = glow.uniforms.h.value = reduced ? 1 : ease(clamp(time / 2.6));
    const q = lerp(HEAD[i], HEAD[i + 1], t); path.getPointAt(q, box.position); path.getTangentAt(q, tan);
    const inGap = 1 - smooth(.02, .07, Math.abs(q - .5));
    box.position.y += lerp(.36, 0, inGap); box.position.z += inGap * 1.0; box.rotation.y = Math.atan2(-tan.z, tan.x) + (reduced ? 0 : Math.sin(time * .9) * .12);
  });
}
