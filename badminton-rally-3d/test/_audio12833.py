# -*- coding: utf-8 -*-
"""v1.28.33 — 게임 효과음 출력 실측 (OfflineAudioContext 렌더 피크 · RMS)

  python3 test/_audio12833.py            # 로컬 (js/audio.js?v=1.28.33)
  python3 test/_audio12833.py --live     # 라이브

같은 사운드 목록을 OfflineAudioContext 로 렌더해 최대 진폭(peak, dBFS)과 RMS(dBFS)를 잽니다.
마스터 게인·컴프레서를 바꾸기 전/후를 같은 스크립트로 재서 비교합니다.
"""
import argparse
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
import _playlib as P

ap = argparse.ArgumentParser()
ap.add_argument('--live', action='store_true')
args = ap.parse_args()

PORT = 9396
if args.live:
    url = 'https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=12833&test=1'
else:
    P.serve(PORT)
    url = 'http://127.0.0.1:%d/?test=1&nc=audio12833' % PORT

PROBE = r"""async () => {
  const mod = await import('./js/audio.js?v=1.28.33');
  const sfx = mod.sfx;
  sfx.muted = false;
  const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  const RealAC = window.AudioContext;
  const RealWAC = window.webkitAudioContext;
  const SR = 44100;
  const renderOne = async (fn) => {
    let off = null;
    window.AudioContext = function () { off = new OAC(2, SR, SR * 1.4); return off; };
    window.webkitAudioContext = window.AudioContext;
    sfx.ctx = null; sfx.master = null; sfx.noiseBuf = null;
    sfx.unlock();
    window.AudioContext = RealAC; window.webkitAudioContext = RealWAC;
    fn();
    const buf = await off.startRendering();
    let peak = 0, sum = 0, n = 0;
    for (let ch = 0; ch < buf.numberOfChannels; ch++) {
      const d = buf.getChannelData(ch);
      for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > peak) peak = a; sum += d[i] * d[i]; n += 1; }
    }
    const rms = Math.sqrt(sum / Math.max(1, n));
    const db = (x) => +(20 * Math.log10(Math.max(1e-6, x))).toFixed(1);
    return { peak: +peak.toFixed(3), peakDb: db(peak), rmsDb: db(rms) };
  };
  const out = {};
  out.hit_smash = await renderOne(() => sfx.hit('smash', 1, 0));
  out.hit_clear = await renderOne(() => sfx.hit('clear', 1, 0));
  out.hit_drive = await renderOne(() => sfx.hit('drive', 1, 0));
  out.hit_serve = await renderOne(() => sfx.hit('serve', 0.9, 0));
  out.point_win = await renderOne(() => sfx.point(true, 0.5));
  out.refCue = await renderOne(() => sfx.refCue(true));
  out.clap = await renderOne(() => sfx.clap(0.6));
  out.footstep = await renderOne(() => sfx.footstep(1));
  out.squeak = await renderOne(() => sfx.squeak(0.6));
  out.skill = await renderOne(() => sfx.skill('flame_smash', 'active'));
  out.ui = await renderOne(() => sfx.ui());
  out.net = await renderOne(() => sfx.net());
  out.jump = await renderOne(() => sfx.jump());
  out.land = await renderOne(() => sfx.land());
  out.edge_smash_evo3 = await renderOne(() => sfx.hit('smash', 1.35, 3));
  out.edge_point_max = await renderOne(() => sfx.point(true, 1));
  out.edge_clap_max = await renderOne(() => sfx.clap(1));
  out.edge_burst = await renderOne(() => sfx.skill('flame_smash', 'burst'));
  out.edge_cast = await renderOne(() => sfx.skill('flame_smash', 'cast'));
  out.edge_freeze = await renderOne(() => sfx.skill('time_freeze', 'active'));
  out.edge_block = await renderOne(() => sfx.skill('iron_defense', 'block'));
  out.edge_gale = await renderOne(() => sfx.skill('gale_step', 'active'));
  out.buy = await renderOne(() => sfx.buy());
  out.lose = await renderOne(() => sfx.lose());
  // 마스터 경로 설정값
  out.chain = { masterGain: +sfx.master.gain.value.toFixed(3) };
  const c = sfx.ctx;
  out.ctxState = c.state;
  return out;
}"""

with P.sync_playwright() as p:
    b = P.launch(p)
    errs = []
    pg = P.page(b, url, w=390, h=844, errs=errs)
    res = pg.evaluate(PROBE)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print('errs', errs)
    b.close()
