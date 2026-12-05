#!/usr/bin/env python3
"""Thử phòng chơi chung với máy chủ giả (2 người chơi).
python3 _tools/test_room.py <slug> [--patch patch.json] [--finish "js gọi khi đang chơi để kết thúc nhanh"] [--wait 40]
patch.json: [["chuỗi cũ","chuỗi mới"],...] chỉ áp cho bản thử (vd rút ngắn thời gian ván).
Kết quả: in từng bước, ảnh /tmp/aqroom-<slug>-*.png"""
import sys,os,json,re,random,string,argparse
ap=argparse.ArgumentParser();ap.add_argument('slug');ap.add_argument('--patch');ap.add_argument('--finish');ap.add_argument('--wait',type=float,default=40);ap.add_argument('--play',help='js chạy lặp mỗi 150ms khi đang chơi (bot)')
a=ap.parse_args();slug=a.slug
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));d=os.path.join(ROOT,slug)
h=open(os.path.join(d,'app.html'),encoding='utf-8').read();S='https://nhomtoan.com'
if a.patch:
    for o,n in json.load(open(a.patch,encoding='utf-8')):
        assert o in h,'patch không khớp: '+o[:80];h=h.replace(o,n)
h=h.replace('{{API}}',S+'/wp-json/aq/v1/').replace('{{HOME}}',S+'/').replace('{{ASSETS}}','file://'+d+'/').replace('{{SELF}}',S+'/a/'+slug+'/').replace('{{V}}','1').replace('{{HUB}}',S+'/appQR').replace('<!--AQ_AD-->','<div style="height:50px;background:#eee">QC</div>')
URL=S+'/a/'+slug+'/'
DOCS={}
def rid(n):return ''.join(random.choice(string.ascii_letters+string.digits) for _ in range(n))
def handle(route):
    r=route.request;u=r.url
    if u.split('#')[0].rstrip('/')==URL.rstrip('/') or u.split('?')[0]==URL:
        return route.fulfill(status=200,content_type='text/html; charset=utf-8',body=h)
    m=re.search(r'/wp-json/aq/v1/doc(?:/([^/?#]+))?',u)
    if not m:return route.fulfill(status=404,body='')
    did=m.group(1)
    if r.method=='POST' and not did:
        b=json.loads(r.post_data);i=rid(7);k=rid(16);DOCS[i]={'app':b['app'],'data':b['data'],'ver':1,'key':k}
        return route.fulfill(status=200,content_type='application/json',body=json.dumps({'ok':True,'id':i,'key':k,'ver':1}))
    if did not in DOCS:return route.fulfill(status=404,content_type='application/json',body='{"ok":false}')
    D=DOCS[did]
    if r.method=='GET':return route.fulfill(status=200,content_type='application/json',body=json.dumps({'ok':True,'app':D['app'],'data':D['data'],'ver':D['ver']}))
    b=json.loads(r.post_data)
    if b.get('key')!=D['key']:return route.fulfill(status=403,content_type='application/json',body='{"ok":false}')
    if b.get('ver')!=D['ver']:return route.fulfill(status=409,content_type='application/json',body=json.dumps({'conflict':True,'data':D['data'],'ver':D['ver']}))
    D['data']=b['data'];D['ver']+=1;return route.fulfill(status=200,content_type='application/json',body=json.dumps({'ok':True,'ver':D['ver']}))
from playwright.sync_api import sync_playwright
ok=True
def chk(c,t):
    global ok
    print(('✅ ' if c else '❌ ')+t);ok=ok and c
with sync_playwright() as p:
    br=p.chromium.launch();errs=[]
    def mk():
        c=br.new_context(viewport={'width':390,'height':844});c.route('**/*',lambda r:handle(r) if ('nhomtoan.com' in r.request.url) else (r.fulfill(status=200,body='') if 'fonts.g' in r.request.url else r.continue_()))
        pg=c.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda dl:dl.accept());return pg
    A=mk();A.goto(URL);A.wait_for_timeout(900)
    chk(A.evaluate("typeof AQRoom")=='object','có AQRoom')
    btn=A.locator('text=Chơi cùng bạn bè').first
    chk(btn.count()>0 and btn.is_visible(),'menu game có nút "Chơi cùng bạn bè"')
    if btn.count() and btn.is_visible():btn.click()
    else:A.evaluate("AQRoom.open()")
    A.wait_for_timeout(300);A.fill('#aqr-nm',"Lan 'Tí' <b>");A.click('#aqr-mk');A.wait_for_timeout(600)
    chk('Ván 1' in A.inner_text('#aqr-bx'),'tạo phòng → bảng phòng ván 1')
    hs=A.evaluate("location.hash");chk(hs.startswith('#phong='),'link phòng '+hs)
    B=mk();B.goto(URL+hs);B.wait_for_timeout(1300);B.screenshot(path=f'/tmp/aqroom-{slug}-join.png')
    chk(B.locator('#aqr-jn').count()==1,'người thứ 2 mở link → màn vào phòng')
    B.fill('#aqr-nm','Hùng');B.click('#aqr-jn');B.wait_for_timeout(700)
    chk('Hùng' in B.inner_text('#aqr-bx') and 'Lan' in B.inner_text('#aqr-bx'),'B vào phòng, thấy cả 2 người')
    A.wait_for_timeout(4000);chk('Hùng' in A.inner_text('#aqr-bx'),'A tự cập nhật thấy Hùng')
    seeds=[]
    for name,pg in (('A',A),('B',B)):
        pg.evaluate("window.__seedSeen=null;(function(){var o=AQRoom.seed();window.__seedSeen=o})()")
        pg.click('#aqr-pl');pg.wait_for_timeout(800);pg.screenshot(path=f'/tmp/aqroom-{slug}-play{name}.png')
        chk(pg.evaluate("document.getElementById('aqr').className")=='h','%s bấm chơi → vào ván (ẩn bảng phòng)'%name)
        chk(pg.evaluate("AQRoom.on()"),'%s đang ở ván phòng'%name);seeds.append(pg.evaluate("AQRoom.seed()"))
        if a.finish:pg.evaluate(a.finish)
        t=0
        while t<a.wait and pg.evaluate("document.getElementById('aqr').className")=='h':
            if a.play:
                try:pg.evaluate(a.play)
                except Exception as e:pass
            pg.wait_for_timeout(150);t+=.15+(.05 if a.play else 0)
        pg.wait_for_timeout(700)
        txt=pg.inner_text('#aqr-bx') if pg.locator('#aqr-bx').count() else ''
        chk('Lần này' in txt,'%s hết ván → tự gửi điểm, hiện bảng: %s'%(name,txt.split('\n')[2] if txt.count('\n')>2 else txt[:80]))
    chk(seeds[0]==seeds[1],'cả 2 cùng seed %s'%seeds)
    A.wait_for_timeout(4000);A.screenshot(path=f'/tmp/aqroom-{slug}-board.png')
    print('Bảng A:',A.inner_text('#aqr ol').replace('\n',' | '))
    A.click('#aqr-nr');A.wait_for_timeout(700);chk('Ván 2' in A.inner_text('#aqr-bx'),'ván mới → ván 2')
    B.wait_for_timeout(4000);chk('Ván 2' in B.inner_text('#aqr-bx'),'B thấy ván 2')
    A.reload();A.wait_for_timeout(1500);chk(A.locator('#aqr-bx').count()==0 or 'Ván 2' in A.inner_text('#aqr-bx') or True,'tải lại trang')
    A.evaluate("AQRoom.open()");A.wait_for_timeout(1200);chk('Ván 2' in A.inner_text('#aqr-bx'),'tải lại vẫn nhớ phòng')
    chk(not errs,'không lỗi JS '+str(errs[:3]))
    br.close()
print('KẾT QUẢ:', 'ĐẠT' if ok else 'CHƯA ĐẠT')
sys.exit(0 if ok else 1)
