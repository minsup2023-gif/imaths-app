"""Công cụ của kho App QR.

  python3 _tools/build.py setup            # tải apktool (qua npm) về /tmp/apkt
  python3 _tools/build.py check <slug>...  # kiểm tra app: meta, kích thước, chạy thử trong Chromium, chụp màn hình /tmp/appqr-<slug>.png
  python3 _tools/build.py apk <slug>...    # dựng APK vỏ WebView cho app (khóa ký dùng một lần, không lưu)
  python3 _tools/build.py index            # cập nhật index.json (mã băm sha256 từng file) – website đọc file này để kéo app

Chạy từ thư mục appqr/.
"""
import sys, os, json, hashlib, re, subprocess, glob, shutil, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, '_tools')
SITE = 'https://nhomtoan.com'
CATS = {'giai-tri', 'ket-noi', 'hoc-tap', 'tien-ich'}
SLUG = re.compile(r'^[a-z0-9-]{2,40}$')
APKT = '/tmp/apkt/apktool.jar'
UAS = '/tmp/apkt/uber-apk-signer.jar'   # ký bằng apksigner chính thức của Google (v1+v2+v3) + zipalign


def apps():
    return sorted(d for d in os.listdir(ROOT) if SLUG.match(d) and os.path.isfile(os.path.join(ROOT, d, 'meta.json')))


def setup():
    if not os.path.isfile(UAS):
        os.makedirs('/tmp/apkt', exist_ok=True)
        subprocess.run(['curl', '-sL', '-m', '180', '-o', UAS, 'https://github.com/patrickfav/uber-apk-signer/releases/download/v1.3.0/uber-apk-signer-1.3.0.jar'], check=True)
        print('uber-apk-signer OK')
    if os.path.isfile(APKT):
        print('apktool đã có'); return
    os.makedirs('/tmp/apkt', exist_ok=True)
    subprocess.run(['npm', 'pack', 'apktool-jar@2.4.1'], cwd='/tmp/apkt', check=True, capture_output=True)
    tgz = glob.glob('/tmp/apkt/apktool-jar-*.tgz')[0]
    subprocess.run(['tar', 'xzf', tgz, '-C', '/tmp/apkt'], check=True)
    jar = glob.glob('/tmp/apkt/package/bin/apktool_*.jar')[0]
    shutil.copy(jar, APKT)
    print('apktool OK:', APKT)


def check(slug):
    d = os.path.join(ROOT, slug); errs = []
    if not SLUG.match(slug): errs.append('slug sai quy tắc')
    try:
        m = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8'))
    except Exception as e:
        return ['meta.json lỗi: %s' % e]
    for k in ('name', 'tag', 'desc', 'ver', 'cat', 'color', 'bg', 'file'):
        if not m.get(k): errs.append('meta thiếu ' + k)
    if m.get('cat') not in CATS: errs.append('cat phải là một trong ' + ', '.join(sorted(CATS)))
    if len(m.get('name', '')) > 24: errs.append('tên quá dài (≤24 ký tự)')
    if not re.match(r'^\d+\.\d+\.\d+$', m.get('ver', '')): errs.append('ver dạng x.y.z')
    if not re.match(r'^[A-Za-z0-9-]+$', m.get('file', '')): errs.append('file chỉ gồm chữ không dấu, số, gạch ngang')
    h = open(os.path.join(d, 'app.html'), encoding='utf-8').read()
    if len(h.encode()) > 120_000: errs.append('app.html > 120 KB')
    if '<!--AQ_AD-->' not in h: errs.append('thiếu chỗ quảng cáo <!--AQ_AD-->')
    for bad in re.findall(r'<script[^>]+src="([^"]+)"', h):
        errs.append('không được nạp script ngoài: ' + bad)
    if re.search(r'\beval\(|new Function\(', h): errs.append('không dùng eval / new Function')
    ic = os.path.join(d, 'icon.png')
    if not os.path.isfile(ic): errs.append('thiếu icon.png')
    else:
        from PIL import Image
        im = Image.open(ic)
        if im.size != (512, 512): errs.append('icon.png phải 512×512')
    # chạy thử
    html = h.replace('{{API}}', SITE + '/wp-json/aq/v1/').replace('{{HOME}}', SITE + '/').replace('{{ASSETS}}', 'file://' + d + '/') \
            .replace('{{SELF}}', SITE + '/a/' + slug + '/').replace('{{V}}', m.get('ver', '')).replace('{{HUB}}', SITE + '/appQR').replace('<!--AQ_AD-->', '<div style="height:60px;background:#eee;text-align:center">QUẢNG CÁO</div>')
    tmp = tempfile.mkdtemp(); f = os.path.join(tmp, 'index.html'); open(f, 'w', encoding='utf-8').write(html)
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            br = p.chromium.launch(); pg = br.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
            js = []; pg.on('pageerror', lambda e: js.append(str(e)))
            pg.goto('file://' + f); pg.wait_for_timeout(1200)
            pg.screenshot(path='/tmp/appqr-%s.png' % slug)
            if not pg.inner_text('body').strip(): errs.append('trang trống')
            br.close()
        errs += ['lỗi JS: ' + e for e in js]
    except Exception as e:
        errs.append('không chạy thử được: %s' % e)
    return errs


def apk(slug):
    setup()
    d = os.path.join(ROOT, slug); m = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8'))
    sys.path.insert(0, TOOLS); os.environ['APKTOOL'] = APKT
    import gen
    pkg = 'vn.nhomtoan.' + re.sub(r'[^a-z0-9]', '', slug)
    if pkg[-1].isdigit() or pkg.split('.')[-1][0].isdigit(): pkg = 'vn.nhomtoan.a' + re.sub(r'[^a-z0-9]', '', slug)
    cfg = {'pkg': pkg, 'name': m['name'], 'ver': m['ver'], 'code': int(m.get('code', 1)), 'url': SITE + '/a/' + slug + '/', 'bridge': 'NTApp',
           'icon': os.path.join(d, 'icon.png'), 'bg': m['bg'], 'bar': m['color']}
    unsigned = gen.build(cfg, None)
    out = tempfile.mkdtemp()
    r = subprocess.run(['java', '-jar', UAS, '-a', unsigned, '-o', out, '--allowResign'], capture_output=True, text=True)
    signed = glob.glob(out + '/*-aligned-debugSigned.apk')
    if r.returncode or not signed:
        print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit('ký APK lỗi')
    shutil.copy(signed[0], os.path.join(d, 'app.apk')); shutil.rmtree(out)
    print('APK OK:', slug, os.path.getsize(os.path.join(d, 'app.apk')), 'bytes')


def index():
    out = {'updated': __import__('datetime').datetime.now(__import__('datetime').timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'apps': []}
    for s in apps():
        m = json.load(open(os.path.join(ROOT, s, 'meta.json'), encoding='utf-8'))
        files = {}
        for fn in ('meta.json', 'app.html', 'icon.png', 'app.apk'):
            p = os.path.join(ROOT, s, fn)
            if os.path.isfile(p): files[fn] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out['apps'].append({'slug': s, 'name': m['name'], 'tag': m.get('tag', ''), 'cat': m.get('cat', ''), 'ver': m.get('ver', '1.0.0'), 'files': files})
    json.dump(out, open(os.path.join(ROOT, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('index.json:', len(out['apps']), 'app')


if __name__ == '__main__':
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    if cmd == 'setup': setup()
    elif cmd == 'check':
        bad = 0
        for s in args:
            e = check(s); print(('✅ ' if not e else '❌ ') + s + ('' if not e else '\n   - ' + '\n   - '.join(e))); bad += bool(e)
        sys.exit(1 if bad else 0)
    elif cmd == 'apk':
        for s in args: apk(s)
    elif cmd == 'index': index()
    else: print(__doc__)
