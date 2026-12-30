# -*- coding: utf-8 -*-
"""v1.28.85 — 시우 로비 얼굴·톡! 4종 캡처(새 세션에서 짧게)"""
import http.server, json, os, socketserver, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import _playlib as P
from PIL import Image, ImageDraw, ImageFont
try: KFONT = ImageFont.truetype('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', 16)
except Exception: KFONT = None
DIR='/workspace/work/court-smash-dist'; PORT=9588; OUT='/workspace/downloads'; SCR='/workspace/work/scratch85'
socketserver.ThreadingTCPServer.allow_reuse_address=True
class Srv(socketserver.ThreadingTCPServer): daemon_threads=True
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
server=Srv(('127.0.0.1',PORT), lambda *a,**k: Q(*a,directory=DIR,**k))
threading.Thread(target=server.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/?v85s=1&nc=%d'%(PORT,int(time.time()))
res=[]; fails=[]
def check(n,ok,d=None):
    res.append({'name':n,'ok':bool(ok),'detail':d}); print(('PASS ' if ok else 'FAIL ')+n+('  '+json.dumps(d,ensure_ascii=True)[:420] if d is not None else ''),flush=True)
    if not ok: fails.append(n)
def cap(pg,path,clip=None):
    for k in range(3):
        try: pg.screenshot(path=path,timeout=25000, **({'clip':clip} if clip else {})); return True
        except Exception as e: print('retry',str(e)[:40],flush=True); pg.wait_for_timeout(300)
    return False
def sheet(files,texts,out):
    w,h=390,844; im=Image.new('RGB',(w*len(files),h+34),(8,16,30))
    for i,(f,t) in enumerate(zip(files,texts)):
        if not os.path.exists(f): continue
        p=Image.open(f).convert('RGB')
        if p.size!=(w,h): p=p.resize((w,h))
        im.paste(p,(i*w,34)); d=ImageDraw.Draw(im)
        if KFONT: d.text((i*w+8,8),t,fill=(235,245,255),font=KFONT)
    im.save(out); return os.path.getsize(out)
with sync_playwright() as p:
    br=P.launch(p)
    ctx=br.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,locale='ko-KR')
    ctx.route('**/*', lambda rt: rt.abort() if any(x in rt.request.url for x in P.EXT) else rt.continue_())
    pg=ctx.new_page(); errs=[]; glogs=[]
    pg.on('console', lambda m: errs.append('console: '+m.text[:180]) if m.type=='error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: '+str(e)[:180]))
    pg.on('console', lambda m: glogs.append(m.type+': '+m.text[:120]) if ('ontext' in m.text or 'THREE' in m.text) else None)
    pg.goto(URL,wait_until='commit',timeout=60000)
    pg.wait_for_function("() => !!(window.__SPLASH && window.__SPLASH.hidden)",timeout=45000)
    pg.wait_for_function("() => { try { return window.__SR.vrmState().status === 'ready'; } catch(e){ return false; } }",timeout=30000)
    if pg.evaluate("() => window.__SR.avatar()") != 'siwoo':
        pg.evaluate("() => window.__SR.setAvatar('siwoo', { toast: false })")
        pg.wait_for_function("() => { const v=window.__SR.vrmState(); return v.avatar==='siwoo' && v.status==='ready' && v.bodyVisible===false; }",timeout=45000)
    pg.wait_for_timeout(7000)
    st=pg.evaluate("() => ({ ctl: window.__SR.vrmState().ctl, cam: window.__SR.lobbyState().cam, mp: window.__SR.menuProj().vrm })")
    cap(pg, os.path.join(OUT,'v12885-siwoo-lobby.png'))
    # 얼굴 확대
    eyes=(st['mp'] or {}).get('eyes') or {'x':195,'y':300}
    x=max(0,int(eyes['x']-70)); y=max(0,int(eyes['y']-62)); w=140; h=150
    fp=os.path.join(SCR,'face_siwoo_lobby.png'); cap(pg,fp,{'x':x,'y':y,'width':w,'height':h})
    Image.open(fp).convert('RGB').resize((w*3,h*3),Image.LANCZOS).save(os.path.join(OUT,'v12885-siwoo-face-lobby.png'))
    ids=pg.evaluate("() => window.__SR.lobby.state().body.list")
    names={'fist_bump':'주먹 불끈','cool_hi':'쿨한 손인사','racket_tap':'라켓 톡톡','cheer_up':'파이팅'}
    files=[]; texts=[]; reacts={}
    for rid in ids:
        pg.evaluate("(id) => window.__SR.lobby.tap(id)", rid)
        pg.wait_for_function("() => { const a=window.__SR.body().lobbyA; return !!a && a.t>=0.45; }",timeout=30000,polling=30)
        sp=os.path.join(SCR,'siwoo_%s.png'%rid); cap(pg,sp); files.append(sp); texts.append('시우 — '+names.get(rid,rid))
        reacts[rid]=pg.evaluate("() => { const S=window.__SR,c=S.vrm().state(),ls=S.lobby.state(); return { ctl:c, bubble:ls.bubbleOn, txt:ls.bubbleTxt }; }")
        pg.wait_for_function("() => !window.__SR.body().lobbyA",timeout=60000,polling=100)
        pg.wait_for_timeout(120)
    sz=sheet(files,texts,os.path.join(OUT,'v12885-siwoo-reactions.png'))
    check('S1 시우 로비 정면·웃는 얼굴 — cam.yaw %.3f · smile %.2f · joy %.2f · blink %s · finger %s' % (st['cam'].get('yaw',9), st['ctl'].get('smile',-1), st['ctl'].get('joy',-1), st['ctl'].get('blink'), st['ctl'].get('fingerPose')),
          abs(st['cam'].get('yaw',9))<0.02 and st['ctl'].get('smile',0)>=0.5 and st['ctl'].get('joy',9)<=0.12 and st['ctl'].get('blink') is False, st['ctl'])
    check('S2 시우 톡! 4종 — 캡처 %dB · 말풍선 %s · 손가락 %s' % (sz, {k:v.get('bubble') for k,v in reacts.items()}, {k:(v['ctl'].get('fingerPose') or {}) for k,v in reacts.items()}),
          sz>5000 and all(v.get('bubble') for v in reacts.values()) and (reacts.get('fist_bump',{}).get('ctl',{}).get('fingerPose') or {}).get('L')=='fist', {k:v.get('txt') for k,v in reacts.items()})
    check('S3 시우 콘솔 오류 0 · GL 로그 %d' % len(glogs), len(errs)==0, {'errs':errs[:3],'glogs':glogs[:4]})
    json.dump({'ver':'1.28.85','pass':len(res)-len(fails),'total':len(res),'fails':fails,'results':res}, open(os.path.join(OUT,'verify-v12885-siwoo.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)
    print('==== RESULT %d/%d fails=%s' % (len(res)-len(fails), len(res), fails), flush=True)
    br.close(); server.shutdown()
