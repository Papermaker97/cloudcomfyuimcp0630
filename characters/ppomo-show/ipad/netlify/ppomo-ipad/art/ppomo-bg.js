// Ppomo background, drawn in code (SVG) so it stays sharp on any screen.
// Follows the artist's background: polka-dot cloud corners + lace on top, lilac gingham sides with wavy
// pink/mint ribbons, a pink middle, blue and pink cloud bands + lace at the bottom, puffy clouds, confetti.
// Usage: <div id="ppomo-bg"></div> + this script. It fills the element and redraws on resize.
// Written with help from Claude.
(function () {
  const el = document.getElementById('ppomo-bg');
  if (!el) return;
  const W = 1080;

  function rng(seed) { return () => (seed = (seed * 16807) % 2147483647) / 2147483647; }

  // a band whose top edge is a row of bumps (clouds), filled down to the bottom
  // a cloud band: uneven puffs (big, small, medium) on top of a block down to h.
  // Drawn twice (outline underneath, fill on top) so overlapping puffs merge with one clean outline.
  function cloudBand(y, r, h, phase, fill, line) {
    const k = [1, 0.7, 0.9, 0.76, 0.95, 0.68];
    let shapes = `<rect x="-20" y="${y}" width="${W + 40}" height="${h - y}"/>`, x = -r * phase * 2, i = 0;
    while (x < W + r) {
      const rr = r * k[i++ % k.length];
      shapes += `<ellipse cx="${x + rr}" cy="${y + rr * 0.1}" rx="${rr * 1.05}" ry="${rr * 0.8}"/>`;
      x += rr * 1.75;
    }
    return `<g filter="url(#pb-soft)"><g fill="${line}" stroke="${line}" stroke-width="12">${shapes}</g>` +
      `<g fill="${fill}">${shapes}</g></g>`;
  }
  // a band from the top whose bottom edge is a row of bumps
  function bumpsDown(y, r, phase = 0) {
    let d = `M0 0 L0 ${y}`;
    const n = Math.ceil(W / (r * 2)) + 1;
    for (let i = 0; i < n; i++) {
      const x0 = -r * phase + i * r * 2, x1 = x0 + r * 2;
      d += ` L${x0} ${y} A${r} ${r * 0.75} 0 0 0 ${x1} ${y}`;
    }
    return d + ` L${W} ${y} L${W} 0 Z`;
  }
  function wave(x, y0, y1, amp, len) {
    let d = `M${x} ${y0}`;
    for (let y = y0; y < y1; y += len) d += ` q${amp} ${len / 4} 0 ${len / 2} q${-amp} ${len / 4} 0 ${len / 2}`;
    return d;
  }
  function cloud(cx, cy, s) {
    // a puffy cloud: base pill + three bumps
    return `M${cx - 70 * s} ${cy + 22 * s} a${26 * s} ${26 * s} 0 0 1 ${10 * s} ${-46 * s}` +
      ` a${34 * s} ${34 * s} 0 0 1 ${58 * s} ${-22 * s} a${30 * s} ${30 * s} 0 0 1 ${52 * s} ${18 * s}` +
      ` a${24 * s} ${24 * s} 0 0 1 ${20 * s} ${50 * s} Z`;
  }
  function lace(y, flip) {
    // white lace strip: straight edge + scallops + a row of holes
    const r = 18, n = Math.ceil(W / (r * 2)) + 1, s = flip ? -1 : 1;
    let d = `M0 ${y} L${W} ${y} L${W} ${y + s * 26}`;
    for (let i = n; i >= 0; i--) d += ` A${r} ${r} 0 0 ${flip ? 0 : 1} ${i * r * 2 - r * 2} ${y + s * 26}`;
    d += ' Z';
    let holes = '';
    for (let i = 0; i < n; i++) holes += `<circle cx="${i * r * 2 + r}" cy="${y + s * 28}" r="5"/><ellipse cx="${i * r * 2}" cy="${y + s * 13}" rx="3.2" ry="6"/>`;
    return `<path d="${d}" fill="#FFFFFF" stroke="#F4C3DA" stroke-width="2.5"/>` +
      `<g fill="#F8CFE2">${holes}</g>`;
  }

  function build(H) {
    const R = rng(11);
    const side = 135;                       // gingham bands
    const topY = Math.round(H * 0.058);     // bottom of the polka band (the lace hangs from here)
    const blueY = Math.round(H * 0.70);     // blue cloud band
    const pinkY = Math.round(H * 0.815);    // pink cloud band
    const laceB = Math.round(H * 0.94);     // bottom lace
    let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" width="100%" height="100%">
<defs>
  <pattern id="pb-ging" width="48" height="48" patternUnits="userSpaceOnUse">
    <rect width="48" height="48" fill="#E4E2FB"/><rect width="24" height="48" fill="#9E9FE6" opacity="0.5"/>
    <rect width="48" height="24" fill="#9E9FE6" opacity="0.5"/></pattern>
  <pattern id="pb-dots" width="30" height="30" patternUnits="userSpaceOnUse">
    <rect width="30" height="30" fill="#FFC4DA"/><circle cx="7.5" cy="7.5" r="4.6" fill="#FFFFFF"/><circle cx="22.5" cy="22.5" r="4.6" fill="#FFFFFF"/></pattern>
  <pattern id="pb-dots-s" width="20" height="20" patternUnits="userSpaceOnUse">
    <rect width="20" height="20" fill="#FFC9DD"/><circle cx="5" cy="5" r="2.4" fill="#FFFFFF"/><circle cx="15" cy="15" r="2.4" fill="#FFFFFF"/></pattern>
  <linearGradient id="pb-mid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE4EC"/><stop offset="1" stop-color="#FFDCE7"/></linearGradient>
  <linearGradient id="pb-blue" gradientUnits="userSpaceOnUse" x1="0" y1="${blueY - 80}" x2="0" y2="${pinkY + 60}"><stop offset="0" stop-color="#ABBDF3"/><stop offset="1" stop-color="#8FA8EC"/></linearGradient>
  <linearGradient id="pb-pink" gradientUnits="userSpaceOnUse" x1="0" y1="${pinkY - 90}" x2="0" y2="${laceB}"><stop offset="0" stop-color="#FFC6DA"/><stop offset="1" stop-color="#FFB2CD"/></linearGradient>
  <filter id="pb-soft" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#C75B98" flood-opacity="0.2"/></filter>
</defs>
<rect width="${W}" height="${H}" fill="url(#pb-mid)"/>
<rect x="0" y="0" width="${side}" height="${H}" fill="url(#pb-ging)"/>
<rect x="${W - side}" y="0" width="${side}" height="${H}" fill="url(#pb-ging)"/>`;
    // frilly polka ribbon + a mint wave down the inner edge of each gingham band
    for (const [x, ph] of [[side + 6, 1], [W - side - 6, -1]]) {
      const w1 = wave(x, topY + 80, blueY + 60, 14 * ph, 64);
      const w2 = wave(x - 26 * ph, topY + 120, blueY + 40, -16 * ph, 150);
      s += `<g><path d="${w1}" fill="none" stroke="#F6C2D7" stroke-width="72" stroke-linecap="round" opacity="0.5"/><path d="${w1}" fill="none" stroke="#FFFFFF" stroke-width="66" stroke-linecap="round"/>` +
        `<path d="${w1}" fill="none" stroke="url(#pb-dots-s)" stroke-width="56" stroke-linecap="round"/></g>` +
        `<path d="${w2}" fill="none" stroke="#FFFFFF" stroke-width="16" stroke-linecap="round"/>` +
        `<path d="${w2}" fill="none" stroke="#A6E8DA" stroke-width="10" stroke-linecap="round"/>`;
    }
    // top: lilac + mint cloud scallops in the corners, the polka band, the lace, the big polka corner clouds
    for (const [cx, sx] of [[side + 40, 1], [W - side - 40, -1]]) {
      s += `<path d="M${cx - 120 * sx} ${topY} L${cx + 230 * sx} ${topY} a60 46 0 0 ${sx > 0 ? 1 : 0} ${-70 * sx} 70 a70 50 0 0 ${sx > 0 ? 1 : 0} ${-110 * sx} 20 a60 46 0 0 ${sx > 0 ? 1 : 0} ${-170 * sx} 0 Z" fill="#A8E9DC"/>` +
        `<path d="M${cx - 120 * sx} ${topY} L${cx + 190 * sx} ${topY} a56 42 0 0 ${sx > 0 ? 1 : 0} ${-70 * sx} 56 a64 46 0 0 ${sx > 0 ? 1 : 0} ${-110 * sx} 12 a56 42 0 0 ${sx > 0 ? 1 : 0} ${-130 * sx} -10 Z" fill="#C9B8F5"/>`;
    }
    s += `<rect x="0" y="0" width="${W}" height="${topY}" fill="url(#pb-dots)"/>` + lace(topY - 2, false);
    for (const [cx, sx] of [[0, 1], [W, -1]]) {
      const sw = sx > 0 ? 1 : 0;
      s += `<g filter="url(#pb-soft)"><path d="M${cx} ${topY - 10} L${cx + 120 * sx} ${topY - 10} a62 62 0 0 ${sw} ${30 * sx} ${110} a58 58 0 0 ${sw} ${-40 * sx} ${105} a64 60 0 0 ${sw} ${-110 * sx} ${15} Z" fill="url(#pb-dots)" stroke="#FFFFFF" stroke-width="5"/></g>`;
    }
    // bottom: blue cloud band, pink cloud band, lace, polka strip
    s += cloudBand(blueY, 92, H + 10, 0.55, 'url(#pb-blue)', '#D3DDFB') +
      cloudBand(pinkY, 116, H + 10, 0.15, 'url(#pb-pink)', '#FFE6EF') +
      `<rect x="0" y="${laceB}" width="${W}" height="${H - laceB}" fill="url(#pb-dots-s)"/>` + lace(laceB + 2, true);
    // puffy white clouds
    for (const [cx, cy, k] of [[90, blueY - 60, 1.15], [W - 90, blueY + 110, 1.15], [70, pinkY + 110, 0.95], [W - 60, laceB - 10, 1.25], [80, H - 20, 1.1]]) {
      s += `<g filter="url(#pb-soft)"><path d="${cloud(cx, cy, k)}" fill="#FFFFFF" stroke="#FBDDE9" stroke-width="3"/>` +
        `<ellipse cx="${cx - 22 * k}" cy="${cy - 22 * k}" rx="${15 * k}" ry="${6 * k}" fill="#FFF7FB"/>` +
        `<path d="M${cx - 62 * k} ${cy + 14 * k} H${cx + 56 * k}" stroke="#FAD3E3" stroke-width="${8 * k}" stroke-linecap="round" opacity="0.7"/></g>`;
    }
    // confetti, hearts and sparkles near the edges only (the middle stays clean for the camera)
    const COL = ['#FF8FC4', '#8EE0D0', '#B9A2FF', '#86BDFF', '#FFB3D1', '#A9EDDF'];
    for (let i = 0; i < 64; i++) {
      let x, y;
      const zone = i % 4;
      if (zone === 0) { x = R() * (side + 70); y = topY + 150 + R() * (blueY - topY - 150); }
      else if (zone === 1) { x = W - R() * (side + 70); y = topY + 150 + R() * (blueY - topY - 150); }
      else if (zone === 2) { x = R() * W; y = R() * (topY + 90); }
      else { x = R() * W; y = blueY + R() * (laceB - blueY); }
      const c = COL[i % COL.length], rot = Math.round(R() * 180);
      if (i % 7 === 0) s += `<path d="M${x} ${y + 7} c-11 -7 -11 -17 -4 -19 c3 -1 4 0 4 3 c0 -3 1 -4 4 -3 c7 2 7 12 -4 19z" fill="${c}" transform="rotate(${rot % 40 - 20} ${x} ${y})"/>`;
      else s += `<rect x="${x}" y="${y}" width="${10 + R() * 9}" height="${6 + R() * 4}" rx="2" fill="${c}" transform="rotate(${rot} ${x} ${y})"/>`;
    }
    for (const [x, y, r] of [[270, topY + 200, 16], [W - 240, topY + 230, 24], [W - 200, topY + 120, 12], [W - 130, topY + 40, 26]]) {
      s += `<path d="M${x} ${y - r} C${x + r * 0.15} ${y - r * 0.15} ${x + r * 0.15} ${y - r * 0.15} ${x + r} ${y} C${x + r * 0.15} ${y + r * 0.15} ${x + r * 0.15} ${y + r * 0.15} ${x} ${y + r} C${x - r * 0.15} ${y + r * 0.15} ${x - r * 0.15} ${y + r * 0.15} ${x - r} ${y} C${x - r * 0.15} ${y - r * 0.15} ${x - r * 0.15} ${y - r * 0.15} ${x} ${y - r}Z" fill="#FFFFFF"/>`;
    }
    return s + '</svg>';
  }

  let lastH = 0;
  function draw() {
    const H = Math.round(W * Math.min(2.4, Math.max(1.3, innerHeight / Math.max(1, innerWidth))));
    if (Math.abs(H - lastH) < 8) return;
    lastH = H;
    el.innerHTML = build(H);
  }
  draw();
  addEventListener('resize', () => { clearTimeout(draw.t); draw.t = setTimeout(draw, 150); });
})();
