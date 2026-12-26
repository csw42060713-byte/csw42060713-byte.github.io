"""라이브 v1.28.2 캡처 — 메뉴(성장 단계) · 스킬 모달 · 인게임 랠리 · 결과 화면"""
import json, os, sys
sys.path.insert(0,'/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
BASE='https://csw42060713-byte.github.io/badminton-rally-3d/?nocache=1282&test=1'
OUT=P.ROOT+'/downloads'
errs=[]
with sync_playwright() as p:
    b=P.launch(p)
    pg=P.page(b, BASE, errs=errs, tag='LIV')
    print('ver', pg.evaluate("() => (document.querySelector('.m-foot')||{}).textContent||''").replace('\n',' '))
    print('stage', pg.evaluate("() => (document.getElementById('rm-stage')||{}).textContent"), '|', pg.evaluate("() => (document.getElementById('ps-growth')||{}).textContent"))
    pg.screenshot(path=OUT+'/v1282-live-menu.png')
    # 결과 화면 (하단 바 비침 확인)
    d=P.TickDriver(pg)
    pg.click('#start-btn'); d.tick(30)
    pg.evaluate("() => window.__SR.end()"); d.tick(30)
    pg.wait_for_timeout(400)
    pg.evaluate("() => { const c=document.querySelector('#result .overlay-card'); c.scrollTop=40; }")
    d.tick(2); pg.wait_for_timeout(200)
    pg.screenshot(path=OUT+'/v1282-live-result.png')
    print('errs', errs[:3])
    b.close()
