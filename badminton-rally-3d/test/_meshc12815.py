import sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
P.serve(9349)
with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:9349/?test=1&nc=meshcnt', w=390, h=844)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    print(pg.evaluate("""() => { const S = window.__SR; const pb = S.body().root; const sc = pb.parent; let pbN=0; pb.traverse(o=>{ if(o.isMesh) pbN++; });
      let pCast=0; pb.traverse(o=>{ if(o.isMesh && o.castShadow) pCast++; }); const opp = S.opp(); let oN=0, oCast=0; if (opp && opp.athlete && opp.athlete.root) opp.athlete.root.traverse(o=>{ if(o.isMesh){ oN++; if(o.castShadow) oCast++; } });
      let all=0, vis=0; sc.traverse((o)=>{ if(o.isMesh){ all++; let v=true, q=o; while(q){ if(!q.visible){ v=false; break; } q=q.parent; } if(v) vis++; } });
      return { pCast, playerMeshes: pbN, oppMeshes: oN, oppCast: oCast, sceneMeshes: all, visibleMeshes: vis, pbVisible: pb.visible }; }"""))
    b.close()
