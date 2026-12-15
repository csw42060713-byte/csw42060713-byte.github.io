(o) => {
  const S = window.__SR, G = S.G;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  if (G.phase === 'serve' && G.match && G.match.server === 'me' && !G.serveTaken) {
    window.__T = (window.__T || 0) + 1;
    if (window.__T > 14) { window.__T = 0; S.serve(((o.n + window.__T) % 3 === 0) ? 'long' : 'short'); }
  } else if (G.phase === 'serve') { window.__T = 0; window.__MISS = false; }
  if (G.phase !== 'rally') window.__MISS = false;
  if (G.phase === 'rally' && G.sh && !G.sh.landed && !G.netFault) {
    const gd = S.guide();
    if (gd && gd.on && gd.in !== false) {
      S.pos(clamp(gd.x + 0.05, -2.9, 2.9), clamp(gd.z - 0.55, -6.2, -1.15));
    }
    const sh = G.sh;
    if ((G.rallyShots || 0) >= (o.cap || 3)) window.__MISS = true;
    const rr = S.reach();
    if (rr && (rr.ok || (rr.hd <= rr.reach + 1.0 && rr.dy < 1.0 && sh.z < 0)) && !S.body().swingState && sh.y > 0.26) {
      if (window.__MISS) { /* 일부러 놓침 */ }
      else if (Math.random() < (o.miss || 0.0)) window.__MISS = true;
      else S.swing({ type: sh.y > 2.0 ? 'smash' : (sh.y > 1.2 ? 'drive' : 'clear'), power: sh.y > 2.0 ? 0.9 : 0.7, aim: 0 });
    }
  }
  S.tick(1 / 60);
  return { ph: G.phase, me: G.match ? G.match.points.me : 0, ai: G.match ? G.match.points.ai : 0 };
}
