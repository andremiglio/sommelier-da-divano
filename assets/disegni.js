// Disegni a pastello per le slide, nello stile del logo (tratto mosso + tratteggio).
// Ogni disegno lavora su un riquadro 400x400. Usa rough.js (MIT).
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const base = (seed) => ({ stroke: 'currentColor', strokeWidth: 7, roughness: 1.7, bowing: 1.4, seed,
    fill: 'currentColor', fillStyle: 'hachure', hachureGap: 15, fillWeight: 3.5, hachureAngle: -41 });
  const D = {};
  const L = (rc, g, d, o = {}) => g.appendChild(rc.path(d, Object.assign({}, g._o, { fill: undefined }, o)));
  const F = (rc, g, d, o = {}) => g.appendChild(rc.path(d, Object.assign({}, g._o, o)));
  const C = (rc, g, x, y, r, fill, o = {}) => g.appendChild(rc.circle(x, y, r * 2, Object.assign({}, g._o, fill ? {} : { fill: undefined }, o)));
  const T = (g, x, y, s, size, rot = 0) => { const t = document.createElementNS(NS, 'text'); t.setAttribute('x', x); t.setAttribute('y', y);
    t.setAttribute('text-anchor', 'middle'); t.setAttribute('font-family', 'Caveat Brush'); t.setAttribute('font-size', size);
    t.setAttribute('fill', 'currentColor'); if (rot) t.setAttribute('transform', `rotate(${rot} ${x} ${y})`); t.textContent = s; g.appendChild(t); };
  const sparks = (rc, g, x, y, s = 1) => L(rc, g, `M${x} ${y - 26 * s} l0 -22 M${x - 26 * s} ${y - 10 * s} l-18 -12 M${x + 26 * s} ${y - 10 * s} l18 -12`, { strokeWidth: 6 });

  D.bottiglia = (rc, g) => {
    F(rc, g, 'M175 40 h50 v90 c0 30 45 45 45 100 v140 c0 10 -8 16 -18 16 h-104 c-10 0 -18 -6 -18 -16 v-140 c0 -55 45 -70 45 -100Z', { fill: undefined });
    F(rc, g, 'M140 250 h120 v90 h-120Z', { fillStyle: 'hachure', hachureGap: 13 });
    L(rc, g, 'M170 60 h60', { strokeWidth: 9 });
    F(rc, g, 'M180 130 c-20 25 -40 40 -42 90 h28 c2 -40 14 -60 30 -80Z', { hachureGap: 11 });
    sparks(rc, g, 300, 80, .8);
  };
  D.bicchiere = (rc, g) => {
    L(rc, g, 'M110 50 H290 C300 170 260 230 200 236 C140 230 100 170 110 50Z');
    F(rc, g, 'M112 120 H288 C284 190 252 226 200 230 C148 226 116 190 112 120Z');
    L(rc, g, 'M200 236 V340 M130 352 C170 336 230 336 270 352');
    L(rc, g, 'M300 120 c20 10 30 -6 44 4 M60 150 c-14 -8 -22 4 -34 -4', { strokeWidth: 5 });
  };
  D.botte = (rc, g) => {
    F(rc, g, 'M90 110 C70 200 70 260 90 320 L310 320 C330 260 330 200 310 110Z', { hachureGap: 20, hachureAngle: 0, fillWeight: 2.5 });
    g.appendChild(rc.ellipse(200, 110, 220, 50, Object.assign({}, g._o, { fill: '#f6e6d3', fillStyle: 'solid' })));
    g.appendChild(rc.ellipse(200, 110, 120, 22, Object.assign({}, g._o, { fill: undefined, strokeWidth: 5 })));
    L(rc, g, 'M80 170 C150 185 250 185 320 170 M78 265 C150 282 250 282 322 265', { strokeWidth: 9 });
    L(rc, g, 'M60 350 H340', { strokeWidth: 6 });
  };
  D.grappolo = (rc, g) => {
    L(rc, g, 'M200 40 C205 70 200 90 196 110');
    F(rc, g, 'M206 70 C250 30 320 40 340 70 C300 70 280 100 250 100 C230 100 214 90 206 70Z', { hachureGap: 12 });
    const pts = [[150, 130], [196, 125], [242, 132], [128, 175], [174, 172], [220, 172], [264, 178], [150, 218], [196, 216], [242, 220], [172, 260], [218, 262], [196, 302]];
    pts.forEach(([x, y], i) => C(rc, g, x, y, 24, i % 3 === 0, { strokeWidth: 6 }));
  };
  D.cantina = (rc, g) => {
    L(rc, g, 'M60 360 V170 C60 70 340 70 340 170 V360 Z');
    L(rc, g, 'M60 360 H340');
    for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) C(rc, g, 105 + c * 48, 175 + r * 46, 17, (r + c) % 2 === 0, { strokeWidth: 5 });
    L(rc, g, 'M80 155 H320', { strokeWidth: 5 });
  };
  D.casa = (rc, g) => {
    L(rc, g, 'M70 190 L200 80 L330 190');
    F(rc, g, 'M100 170 V350 H300 V170', { fill: undefined });
    F(rc, g, 'M140 220 h60 v60 h-60Z', { hachureGap: 12 });
    L(rc, g, 'M230 350 v-100 h44 v100');
    L(rc, g, 'M255 70 v-40 h30 v70', { strokeWidth: 6 });
    L(rc, g, 'M60 120 c-10 -20 10 -30 0 -50 M345 120 c-10 -20 10 -30 0 -50', { strokeWidth: 5 });
  };
  D.frigo = (rc, g) => {
    L(rc, g, 'M110 40 h180 c12 0 18 8 18 18 v300 c0 10 -6 16 -18 16 h-180 c-12 0 -18 -6 -18 -16 v-300 c0 -10 6 -18 18 -18Z');
    L(rc, g, 'M92 150 H308 M130 90 v34 M130 190 v50', { strokeWidth: 8 });
    const s = (x, y, r) => L(rc, g, `M${x} ${y - r} V${y + r} M${x - r} ${y} H${x + r} M${x - r * .7} ${y - r * .7} L${x + r * .7} ${y + r * .7} M${x + r * .7} ${y - r * .7} L${x - r * .7} ${y + r * .7}`, { strokeWidth: 5 });
    s(220, 255, 40); s(345, 70, 18); s(60, 300, 14);
  };
  D.termometro = (rc, g) => {
    L(rc, g, 'M180 300 V80 a20 20 0 0 1 40 0 V300');
    C(rc, g, 200, 320, 42, true);
    F(rc, g, 'M190 300 V170 h20 V300Z', { hachureGap: 8 });
    for (let i = 0; i < 7; i++) L(rc, g, `M235 ${90 + i * 30} h${i % 2 ? 16 : 30}`, { strokeWidth: 5 });
    L(rc, g, 'M120 110 l-30 -16 M110 160 h-36 M120 210 l-30 16', { strokeWidth: 6 });
  };
  D.mare = (rc, g) => {
    L(rc, g, 'M20 90 q45 -30 90 0 t90 0 t90 0 t90 0');
    L(rc, g, 'M40 130 q45 -24 90 0 t90 0 t90 0', { strokeWidth: 5 });
    L(rc, g, 'M150 190 h100 v150 h-100Z M150 240 h100 M150 290 h100 M200 190 v150', { strokeWidth: 6 });
    F(rc, g, 'M186 205 h12 v20 c0 8 10 12 10 26 v56 h-32 v-56 c0 -14 10 -18 10 -26Z', { hachureGap: 8 });
    F(rc, g, 'M222 205 h12 v20 c0 8 10 12 10 26 v56 h-32 v-56 c0 -14 10 -18 10 -26Z', { hachureGap: 8 });
    [[100, 230, 12], [80, 280, 8], [310, 210, 10], [330, 260, 7]].forEach(([x, y, r]) => C(rc, g, x, y, r, false, { strokeWidth: 5 }));
    L(rc, g, 'M20 370 q60 -24 120 -6 t120 -4 t120 6');
  };
  D.sassi = (rc, g) => {
    F(rc, g, 'M60 340 C50 290 110 260 160 280 C200 300 210 340 180 360Z', { hachureGap: 13 });
    F(rc, g, 'M170 350 C160 280 240 250 290 280 C340 310 330 350 300 362Z', { fill: undefined });
    F(rc, g, 'M120 270 C120 220 190 200 220 230 C250 260 230 285 200 285Z', { hachureGap: 17, hachureAngle: 30 });
    F(rc, g, 'M280 260 C285 220 330 215 345 245 C355 270 330 280 310 280Z', { hachureGap: 12 });
    L(rc, g, 'M196 120 v80 M196 140 c-30 -30 -60 -10 -70 0 c20 10 50 20 70 0 M196 160 c30 -30 60 -10 70 0 c-20 10 -50 20 -70 0', { strokeWidth: 6 });
  };
  D.abbazia = (rc, g) => {
    L(rc, g, 'M60 360 V220 L130 160 L200 220 V360 M200 360 V130 L250 80 L300 130 V360 M60 360 H340');
    L(rc, g, 'M250 80 V30 M235 46 H265');
    F(rc, g, 'M235 170 c0 -20 30 -20 30 0 v30 h-30Z', { hachureGap: 8 });
    F(rc, g, 'M110 360 v-60 c0 -24 40 -24 40 0 v60', { hachureGap: 12 });
    L(rc, g, 'M300 360 h40 v-90 l-20 -16 l-20 16', { strokeWidth: 6 });
  };
  D.corona = (rc, g) => {
    F(rc, g, 'M80 300 L60 130 L140 210 L200 100 L260 210 L340 130 L320 300Z', { hachureGap: 16 });
    L(rc, g, 'M80 330 H320', { strokeWidth: 12 });
    [[60, 120], [200, 88], [340, 120]].forEach(([x, y]) => C(rc, g, x, y, 14, true, { strokeWidth: 5 }));
    sparks(rc, g, 200, 60, .9);
  };
  D.medaglia = (rc, g) => {
    F(rc, g, 'M150 40 L200 150 L250 40 M180 40 L200 90 L220 40', { fill: undefined });
    F(rc, g, 'M150 40 h40 l30 110 h-40Z', { hachureGap: 10 });
    C(rc, g, 200, 240, 90, false);
    C(rc, g, 200, 240, 62, true, { hachureGap: 18, strokeWidth: 5 });
    T(g, 200, 262, '★', 70);
  };
  D.libro = (rc, g) => {
    F(rc, g, 'M60 110 C120 90 170 100 200 125 V340 C170 315 120 305 60 325Z', { fill: undefined });
    F(rc, g, 'M340 110 C280 90 230 100 200 125 V340 C230 315 280 305 340 325Z', { hachureGap: 18 });
    for (let i = 0; i < 5; i++) L(rc, g, `M85 ${150 + i * 32} C120 ${140 + i * 32} 160 ${146 + i * 32} 180 ${156 + i * 32}`, { strokeWidth: 5 });
  };
  D.regole = (rc, g) => {
    D.libro(rc, g);
    L(rc, g, 'M90 60 L320 360 M320 60 L90 360', { strokeWidth: 12 });
  };
  D.stelle = (rc, g) => {
    L(rc, g, 'M120 200 H280 C280 260 245 285 200 285 C155 285 120 260 120 200Z');
    L(rc, g, 'M200 285 V350 M150 360 C180 350 220 350 250 360');
    const st = (x, y, r) => F(rc, g, `M${x} ${y - r} L${x + r * .28} ${y - r * .28} L${x + r} ${y} L${x + r * .28} ${y + r * .28} L${x} ${y + r} L${x - r * .28} ${y + r * .28} L${x - r} ${y} L${x - r * .28} ${y - r * .28}Z`, { hachureGap: 7 });
    st(110, 80, 40); st(280, 60, 30); st(330, 160, 20); st(60, 180, 18); st(200, 120, 22);
    [[170, 240, 8], [215, 228, 6], [240, 252, 9]].forEach(([x, y, r]) => C(rc, g, x, y, r, false, { strokeWidth: 4 }));
  };
  D.lente = (rc, g) => {
    L(rc, g, 'M60 50 h220 v300 h-220Z');
    for (let i = 0; i < 4; i++) L(rc, g, `M90 ${100 + i * 34} h${160 - i * 30}`, { strokeWidth: 5 });
    C(rc, g, 230, 230, 80, false, { strokeWidth: 9 });
    F(rc, g, 'M285 290 l70 70 l-20 20 l-70 -70Z', { hachureGap: 6 });
    T(g, 230, 252, 'RM', 64);
  };
  D.calendario = (rc, g, arg) => {
    F(rc, g, 'M70 80 h260 v270 h-260Z', { fill: undefined });
    F(rc, g, 'M70 80 h260 v60 h-260Z', { hachureGap: 11 });
    L(rc, g, 'M130 50 v60 M270 50 v60', { strokeWidth: 10 });
    T(g, 200, 285, arg || '1971', !arg || arg.length <= 4 ? 120 : 72);
  };
  D.anelli = (rc, g) => {
    C(rc, g, 160, 230, 80, false, { strokeWidth: 10 });
    C(rc, g, 250, 230, 80, false, { strokeWidth: 10 });
    F(rc, g, 'M140 150 l20 -40 l20 40 l-20 14Z', { hachureGap: 7 });
    sparks(rc, g, 290, 120, .8);
  };
  D.fumetto = (rc, g) => {
    F(rc, g, 'M60 80 h280 c12 0 20 8 20 20 v150 c0 12 -8 20 -20 20 h-160 l-60 60 v-60 h-60 c-12 0 -20 -8 -20 -20 v-150 c0 -12 8 -20 20 -20Z', { fill: undefined });
    [[150, 175], [200, 175], [250, 175]].forEach(([x, y]) => C(rc, g, x, y, 14, true, { strokeWidth: 5 }));
  };
  D.prezzo = (rc, g, arg) => {
    F(rc, g, 'M120 70 h170 c10 0 16 6 16 16 v230 c0 10 -6 16 -16 16 h-170 l-60 -60 v-142Z', { fill: undefined });
    C(rc, g, 100, 200, 14, true, { strokeWidth: 5 });
    T(g, 215, 230, arg || '€', arg ? 84 : 140);
  };

  // elenco usato dal robot
  window.DISEGNI_NOMI = Object.keys(D);
  window.disegna = function () {
    for (const sv of document.querySelectorAll('svg.rd')) {
      const nome = sv.dataset.d; if (!D[nome]) continue;
      const rc = rough.svg(sv); const g = document.createElementNS(NS, 'g');
      g._o = base(+sv.dataset.seed || 7); sv.appendChild(g);
      D[nome](rc, g, sv.dataset.arg || '');
    }
  };
})();
