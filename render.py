"""Dựng MV 'Chỗ thủng không tên' – ghép cảnh, chuyển động, hạt, lời karaoke, hạt phim."""
import cv2, numpy as np, math, random, subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = '/home/claude/mv1/'; L = D + 'layers/'
FPS = 30; OW, OH = 1920, 1080; LW, LH = 2112, 1188
DUR = 317.6

def rgba(name): return cv2.imread(L + name + '.png', cv2.IMREAD_UNCHANGED)
def over(dst, src, x, y):
    h, w = src.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[:, :, 3:4].astype(np.float32) / 255
    d = dst[y0:y1, x0:x1]; d[:] = (s[:, :, :3] * a + d * (1 - a)).astype(np.uint8)
def comp(bg, st=None):
    b = rgba('bg_' + bg)[:, :, :3].copy()
    if st: over(b, rgba('st_' + st), 0, 0)
    return b
CACHE = {}
def base(key):
    if key not in CACHE:
        k = key.split('+'); CACHE[key] = comp(k[0], k[1] if len(k) > 1 and k[1] else None) if not k[0].startswith('basin') else rgba(k[0])[:, :, :3].copy()
    return CACHE[key]
SP = {n: rgba('sp_' + n) for n in ['walkbike_morning', 'walkbike_rain', 'car_city', 'car_gold', 'walker_gold']}
KID = rgba('kid_sepia')

def road_y(x):  # mép trên con đường (bezier) – tìm y theo x
    P0, P1, P2, P3 = (0, 1010), (700, 990), (1300, 800), (2112, 650)
    lo, hi = 0.0, 1.0
    for _ in range(30):
        t = (lo + hi) / 2; bx = (1 - t) ** 3 * P0[0] + 3 * (1 - t) ** 2 * t * P1[0] + 3 * (1 - t) * t * t * P2[0] + t ** 3 * P3[0]
        if bx < x: lo = t
        else: hi = t
    t = lo; return (1 - t) ** 3 * P0[1] + 3 * (1 - t) ** 2 * t * P1[1] + 3 * (1 - t) * t * t * P2[1] + t ** 3 * P3[1]

# ---------- âm lượng theo khung (cho ánh sáng nhịp theo nhạc) ----------
pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + 'song.mp3', '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
hop = 8000 // FPS; env = np.array([np.sqrt(np.mean(pcm[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(len(pcm) // hop)])
env = env / (np.percentile(env, 98) + 1e-6); env = np.clip(env, 0, 1.2)
env = np.convolve(env, np.ones(5) / 5, 'same')
def E(t): i = int(t * FPS); return float(env[min(i, len(env) - 1)])

# ---------- cảnh ----------
# (bắt đầu, kết thúc, khóa nền, kiểu hạt, hướng máy)
SC = [
 (0, 31.4, 'dawn+dawn', 'mist', 'in'),
 (31.4, 61.0, 'morning+morning', 'dust', 'in'),
 (61.0, 75.4, 'morning+morning', 'dust+walkin', 'out'),
 (75.4, 94.5, 'basin_warm', 'bubbles', 'in'),
 (94.5, 104.6, 'morning+morning_empty', 'dust', 'in'),
 (104.6, 119.0, 'sepia', 'kid', 'right'),
 (119.0, 133.8, 'city', 'car', 'out'),
 (133.8, 148.6, 'dusk+dusk', 'smoke', 'in'),
 (148.6, 167.7, 'basin_dusk', 'bubbles', 'in'),
 (167.7, 175.0, 'dusk+dusk_empty', 'none', 'in'),
 (175.0, 203.6, 'night+night', 'fireflies', 'left'),
 (203.6, 236.4, 'rain', 'rain+walkrain', 'in'),
 (236.4, 251.0, 'gold+morning', 'dust+carstop', 'out'),
 (251.0, 265.8, 'gold+gold_two', 'dust+carpark', 'in'),
 (265.8, 284.2, 'basin_gold', 'bubbles', 'in'),
 (284.2, 291.9, 'gold+gold_two', 'dust+carpark', 'in'),
 (291.9, 317.6, 'gold+gold_empty', 'outro', 'out'),
]
XF = 1.0
rnd = np.random.default_rng(7)
DUST = rnd.random((70, 4)); RAIN = rnd.random((520, 3)); FF = rnd.random((40, 4))

def particles(img, kind, t, t0, t1):
    lt = t - t0
    if 'dust' in kind or kind == 'mist':
        ov = img.copy()
        for i, (x, y, s, p) in enumerate(DUST):
            xx = int((x * LW + lt * (12 + 18 * s)) % LW); yy = int((y * LH * 0.8 + 30 * math.sin(lt * 0.4 + p * 6)) % LH)
            cv2.circle(ov, (xx, yy), int(2 + 3 * s), (225, 240, 255), -1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.35, img, 0.65, 0, img)
    if kind == 'mist':
        pass
    if 'smoke' in kind or kind in ('dust',) and False:
        pass
    if (kind in ('dust', 'smoke') or 'walkin' in kind) and 'empty' not in SC_KEY[0]:  # khói thuốc từ điếu của ông (ông ở x=600)
        ex, ey = int(600 + 44 * 1.25), int(1000 - 196 * 1.25)
        ov = img.copy()
        for k in range(10):
            ph = (lt * 0.25 + k / 10) % 1.0
            x = int(ex + 18 * math.sin(ph * 7 + k) + ph * 40); y = int(ey - ph * 260); r = int(6 + ph * 34)
            cv2.circle(ov, (x, y), r, (215, 215, 220), -1, cv2.LINE_AA)
        a = 0.10; cv2.addWeighted(ov, a, img, 1 - a, 0, img)
        g = 0.6 + 0.4 * math.sin(lt * 2.3) ** 2  # đốm lửa
        cv2.circle(img, (ex, ey), 6, (60, 120, int(200 + 55 * g)), -1, cv2.LINE_AA)
    if 'walkin' in kind:
        u = min(1, lt / (t1 - t0)); x = int(2050 - u * 900); over(img, SP['walkbike_morning'], x - 280, int(road_y(x) + 45 - 335))
    if kind == 'kid':
        over(img, KID, int(-120 + lt * 14), 0)
    if kind == 'car':
        u = lt / (t1 - t0); x = int(-300 + u * 2500); over(img, SP['car_city'], x - 250, int(road_y(x) + 60 - 205))
    if 'carstop' in kind:
        u = min(1, lt / 7.0); u = 1 - (1 - u) ** 3; x = int(2400 - u * 900); over(img, SP['car_gold'], x - 250, int(road_y(x) + 60 - 205))
    if 'carpark' in kind:
        x = 1500; over(img, SP['car_gold'], x - 250, int(road_y(x) + 60 - 205))
    if kind == 'bubbles':
        ov = img.copy(); cx, cy = 1056, 760
        for k in range(14):
            sp = 0.35 + ((k * 37) % 11) / 22; ph = (lt * sp + k * 0.173) % 1.0
            sx = ((k * 7919) % 997) / 997; sy = ((k * 104729) % 991) / 991
            bx = int(cx + 120 + sx * 380); by = int(cy - 80 + sy * 120); r = int(9 + 18 * sx * (0.4 + ph))
            yy_ = by - int(ph * 40)
            if ph < 0.82:
                cv2.circle(ov, (bx, yy_), r, (240, 248, 252), 2, cv2.LINE_AA)
                cv2.circle(ov, (bx - r // 3, yy_ - r // 3), max(2, r // 4), (255, 255, 255), -1, cv2.LINE_AA)
            else:
                rr = int(r + (ph - 0.82) * 500); cv2.ellipse(ov, (bx, yy_), (rr, int(rr * 0.32)), 0, 0, 360, (225, 238, 242), 2, cv2.LINE_AA)
        for k in range(3):  # gợn sóng lớn
            ph = (lt * 0.18 + k / 3) % 1.0; rr = int(80 + ph * 520)
            cv2.ellipse(ov, (cx + 300, cy - 20), (rr, int(rr * 0.31)), 0, 0, 360, (200, 220, 225), 2, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.75, img, 0.25, 0, img)
    if kind == 'fireflies':
        ov = img.copy()
        for x, y, s, p in FF:
            xx = int(x * LW + 40 * math.sin(lt * 0.3 + p * 9)); yy = int(LH * 0.45 + y * LH * 0.45 + 25 * math.cos(lt * 0.4 + p * 5))
            b = (math.sin(lt * (1 + s) + p * 20) + 1) / 2
            cv2.circle(ov, (xx, yy), int(4 + 4 * b), (120, 255, 230), -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 3); cv2.addWeighted(ov, 0.55, img, 0.6, 0, img)
    if 'rain' in kind:
        u = min(1, lt / (t1 - t0)); x = int(250 + u * 1150); over(img, SP['walkbike_rain'], x - 120, int(road_y(x) + 45 - 335))
        ov = img.copy()
        for x, y, s in RAIN:
            xx = int((x * LW + lt * 260) % LW); yy = int((y * LH + lt * (1500 + 700 * s)) % LH)
            cv2.line(ov, (xx, yy), (xx - 10, yy + int(34 + 30 * s)), (235, 235, 235), 1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.55, img, 0.45, 0, img)
    if kind == 'outro':
        for k in range(4):  # người lên người xuống dốc
            u = ((t - t0) / 40 + k * 0.25) % 1.0; up = k % 2 == 0
            x = int(800 + (u if up else 1 - u) * 1250); over(img, SP['walker_gold'], x - 40, int(road_y(x) + 40 - 200))

def sepia(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); return cv2.merge([(g * 0.72).astype(np.uint8), (g * 0.86).astype(np.uint8), np.clip(g * 1.0, 0, 255).astype(np.uint8)])

SC_KEY = ['']
def scene_frame(i, t):
    t0, t1, key, kind, cam = SC[i]; SC_KEY[0] = key
    img = base(key).copy()
    if key == 'night+night':  # hoàng hôn chuyển dần sang đêm
        a = min(1, max(0, (t - t0) / 14)); img = cv2.addWeighted(base('dusk+dusk'), 1 - a, img, a, 0)
    particles(img, kind, t, t0, t1)
    if kind == 'kid': img = sepia(img)
    # ánh sáng nhịp nhạc
    e = E(t); img = cv2.convertScaleAbs(img, alpha=0.94 + 0.08 * e, beta=0)
    u = (t - t0) / max(1, t1 - t0)
    z = {'in': 1.04 + 0.07 * u, 'out': 1.11 - 0.07 * u, 'left': 1.08, 'right': 1.08}[cam]
    dx = {'left': 60 - 120 * u, 'right': -60 + 120 * u}.get(cam, 0)
    s = OW / LW * z; tx = OW / 2 - s * (LW / 2 + dx); ty = OH / 2 - s * (LH / 2 + 30)
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (OW, OH), flags=cv2.INTER_LINEAR)

# ---------- lời karaoke ----------
FONT = '/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
def font(sz, w='SemiBold'):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
LINES = []
for ln in open(D + 'lyrics.txt', encoding='utf-8').read().strip().split('\n'):
    body, end = ln.rsplit('~', 1); ws = []
    for tok in body.split():
        w, s = tok.rsplit('@', 1); ws.append([w, float(s)])
    LINES.append(dict(words=ws, start=ws[0][1], end=float(end)))
F1 = font(66)
def render_line(L):
    text = ' '.join(w for w, _ in L['words'])
    d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    tw = int(d0.textlength(text, font=F1)) + 40; th = 120
    pos = []; x = 20
    for w, s in L['words']:
        ww = d0.textlength(w + ' ', font=F1); pos.append((x, x + d0.textlength(w, font=F1), s)); x += ww
    def img(col, a):
        im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        sh = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); ds.text((22, 26), text, font=F1, fill=(0, 0, 0, 200))
        sh = sh.filter(ImageFilter.GaussianBlur(6)); im.alpha_composite(sh)
        dd.text((20, 22), text, font=F1, fill=col + (a,)); return np.array(im)[:, :, [2, 1, 0, 3]]
    L['dim'] = img((255, 255, 255), 150); L['lit'] = img((255, 226, 160), 255); L['pos'] = pos; L['w'] = tw
for L_ in LINES: render_line(L_)
def lyric_overlay(frame, t):
    for k, L in enumerate(LINES):
        nxt = LINES[k + 1]['start'] if k + 1 < len(LINES) else 1e9
        a0, a1 = L['start'] - 0.45, min(L['end'] + 0.6, nxt - 0.5)
        if not (a0 <= t <= a1): continue
        fa = min(1, (t - a0) / 0.35, (a1 - t) / 0.35)
        # vị trí sáng theo từ
        px = 0
        for j, (x0, x1, s) in enumerate(L['pos']):
            e = L['pos'][j + 1][2] if j + 1 < len(L['pos']) else L['end']
            if t >= s: px = x0 + (x1 - x0) * min(1, (t - s) / max(0.15, min(e - s, 0.9)))
        img = L['dim'].copy(); n = int(px)
        if n > 0: img[:, :n] = L['lit'][:, :n]
        x = (OW - L['w']) // 2; y = OH - 230 - int((1 - fa) * 12)
        a = img[:, :, 3:4].astype(np.float32) / 255 * fa
        h, w = img.shape[:2]; x0 = max(0, x); w2 = min(w, OW - x0)
        d = frame[y:y + h, x0:x0 + w2]; d[:] = (img[:, :w2, :3] * a[:, :w2] + d * (1 - a[:, :w2])).astype(np.uint8)

# ---------- tiêu đề ----------
def title_card(main, sub):
    im = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1 = font(118, 'Bold'); f2 = font(44, 'Regular')
    tw = d.textlength(main, font=f1); sh = Image.new('RGBA', (OW, OH)); ds = ImageDraw.Draw(sh)
    ds.text(((OW - tw) / 2 + 3, 405), main, font=f1, fill=(0, 0, 0, 170)); sh = sh.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(sh)
    d.text(((OW - tw) / 2, 400), main, font=f1, fill=(255, 240, 215, 255))
    d.line([(OW / 2 - 120, 560), (OW / 2 + 120, 560)], fill=(255, 220, 160, 200), width=2)
    sw = d.textlength(sub, font=f2); d.text(((OW - sw) / 2, 585), sub, font=f2, fill=(255, 235, 210, 230))
    return np.array(im)[:, :, [2, 1, 0, 3]]
TITLE = title_card('Chỗ thủng không tên', 'Minsup')
END = title_card('Chỗ thủng không tên', 'Nhạc & lời: Minsup')
def blend_full(frame, rgba, a):
    if a <= 0: return
    al = rgba[:, :, 3:4].astype(np.float32) / 255 * a; frame[:] = (rgba[:, :, :3] * al + frame * (1 - al)).astype(np.uint8)

# ---------- hậu kỳ ----------
yy, xx = np.mgrid[0:OH, 0:OW]; r = np.sqrt(((xx - OW / 2) / (OW / 2)) ** 2 + ((yy - OH / 2) / (OH / 2)) ** 2)
VIG = np.clip(1.08 - 0.42 * r ** 2.2, 0.35, 1)[:, :, None].astype(np.float32)
VIG8 = (VIG * 255).astype(np.uint8).repeat(3, 2)
GR = [np.clip(rnd.normal(128, 22, (OH // 2, OW // 2)), 0, 255).astype(np.uint8) for _ in range(6)]
GR = [cv2.cvtColor(cv2.resize(g, (OW, OH), interpolation=cv2.INTER_NEAREST), cv2.COLOR_GRAY2BGR) for g in GR]

def frame_at(t):
    i = next(k for k, s in enumerate(SC) if s[0] <= t < s[1]) if t < SC[-1][1] else len(SC) - 1
    f = scene_frame(i, t)
    t0 = SC[i][0]
    if i > 0 and t - t0 < XF:  # chuyển cảnh
        g = scene_frame(i - 1, t); a = (t - t0) / XF; f = cv2.addWeighted(g, 1 - a, f, a, 0)
    f = cv2.multiply(f, VIG8, scale=1 / 255)
    f = cv2.addWeighted(f, 1.0, GR[int(t * FPS) % 6], 0.07, -0.07 * 128)
    # tiêu đề đầu, cuối
    if 3 <= t <= 14: blend_full(f, TITLE, min(1, (t - 3) / 1.5, (14 - t) / 1.5))
    if t >= 306: blend_full(f, END, min(1, (t - 306) / 2))
    lyric_overlay(f, t)
    if t < 1.5: f = (f * (t / 1.5)).astype(np.uint8)
    if t > DUR - 3: f = (f * max(0, (DUR - t) / 3)).astype(np.uint8)
    return f

if __name__ == '__main__':
    a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    if len(sys.argv) > 4:  # ảnh tĩnh để soát
        for tt in sys.argv[4:]: cv2.imwrite(D + 'chk_%s.jpg' % tt, frame_at(float(tt)))
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    n0, n1 = int(round(a * FPS)), int(round(b * FPS))
    for n in range(n0, n1):
        p.stdin.write(frame_at(n / FPS).tobytes())
    p.stdin.close(); p.wait()
    import os; os.replace(out + '.tmp.mp4', out)
