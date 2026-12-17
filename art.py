"""Vẽ các lớp cảnh cho MV 'Chỗ thủng không tên' (cairo, kiểu tranh bóng đổ điện ảnh)."""
import cairocffi as cairo, math, random, os
W, H = 2112, 1188
OUT = '/home/claude/mv1/layers/'; os.makedirs(OUT, exist_ok=True)

def surf(w=W, h=H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)

def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def sky(ctx, stops, sun=None, sunc='#ffd9a0', sunr=60, glow=520, stars=0, seed=1):
    g = cairo.LinearGradient(0, 0, 0, H)
    for p, c in stops: g.add_color_stop_rgba(p, *hexc(c))
    ctx.set_source(g); ctx.paint()
    if stars:
        rnd = random.Random(seed)
        for _ in range(stars):
            x, y = rnd.random() * W, rnd.random() * H * 0.55; r = rnd.random() * 1.6 + 0.3
            ctx.set_source_rgba(1, 1, 1, rnd.random() * 0.6 + 0.2); ctx.arc(x, y, r, 0, 6.3); ctx.fill()
    if sun:
        x, y = sun
        rg = cairo.RadialGradient(x, y, 0, x, y, glow)
        c = hexc(sunc); rg.add_color_stop_rgba(0, c[0], c[1], c[2], 0.55); rg.add_color_stop_rgba(0.25, c[0], c[1], c[2], 0.18); rg.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        ctx.set_source(rg); ctx.paint()
        ctx.set_source_rgba(*hexc(sunc, 0.95)); ctx.arc(x, y, sunr, 0, 6.3); ctx.fill()

def ridge(ctx, base, amp, col, seed, rough=6, a=1.0):
    rnd = random.Random(seed); pts = []
    n = 14
    ph = [rnd.random() * 6.3 for _ in range(rough)]
    for i in range(0, W + 1, 12):
        x = i; y = base
        for k in range(rough): y -= amp / (k + 1) * math.sin(x / W * (k + 1) * 3.1 + ph[k])
        pts.append((x, y))
    ctx.move_to(0, H); [ctx.line_to(*p) for p in pts]; ctx.line_to(W, H); ctx.close_path()
    ctx.set_source_rgba(*hexc(col, a)); ctx.fill()

def mist(ctx, y, h, col, a):
    g = cairo.LinearGradient(0, y - h, 0, y + h)
    c = hexc(col); g.add_color_stop_rgba(0, c[0], c[1], c[2], 0); g.add_color_stop_rgba(0.5, c[0], c[1], c[2], a); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g); ctx.rectangle(0, y - h, W, 2 * h); ctx.fill()

def slope(ctx, col, road, edge=None):
    # con dốc: đồi lên từ trái sang phải, đường đất chạy chéo
    ctx.move_to(0, H); ctx.line_to(0, 900); ctx.curve_to(700, 880, 1300, 700, W, 560); ctx.line_to(W, H); ctx.close_path()
    ctx.set_source_rgba(*hexc(col)); ctx.fill()
    ctx.move_to(0, 1010); ctx.curve_to(700, 990, 1300, 800, W, 650); ctx.line_to(W, 760); ctx.curve_to(1350, 930, 760, 1090, 0, 1110); ctx.close_path()
    ctx.set_source_rgba(*hexc(road)); ctx.fill()
    if edge:
        ctx.set_line_width(3); ctx.set_source_rgba(*hexc(edge, 0.5))
        ctx.move_to(0, 1010); ctx.curve_to(700, 990, 1300, 800, W, 650); ctx.stroke()

def tree(ctx, x, y, s, col):
    ctx.set_source_rgba(*hexc(col))
    ctx.rectangle(x - 6 * s, y - 140 * s, 12 * s, 140 * s); ctx.fill()
    rnd = random.Random(int(x))
    for _ in range(14):
        cx = x + (rnd.random() - 0.5) * 150 * s; cy = y - 150 * s - rnd.random() * 120 * s; r = (40 + rnd.random() * 50) * s
        ctx.arc(cx, cy, r, 0, 6.3); ctx.fill()

def umbrella(ctx, x, y, s, col, cloth):
    # cột + ô vải bạc
    ctx.set_source_rgba(*hexc(col)); ctx.set_line_width(7 * s)
    ctx.move_to(x, y); ctx.line_to(x - 10 * s, y - 300 * s); ctx.stroke()
    ctx.move_to(x - 230 * s, y - 250 * s)
    for i in range(6):
        x0 = x - 230 * s + i * 77 * s; ctx.curve_to(x0 + 20 * s, y - 275 * s, x0 + 57 * s, y - 275 * s, x0 + 77 * s, y - 250 * s)
    ctx.line_to(x + 230 * s, y - 250 * s); ctx.curve_to(x + 150 * s, y - 360 * s, x - 150 * s, y - 380 * s, x - 230 * s, y - 250 * s); ctx.close_path()
    ctx.set_source_rgba(*hexc(cloth)); ctx.fill_preserve(); ctx.set_source_rgba(*hexc(col, 0.6)); ctx.set_line_width(2 * s); ctx.stroke()

def chair(ctx, x, y, s, col):
    ctx.set_source_rgba(*hexc(col)); ctx.set_line_width(6 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-40, 40):
        ctx.move_to(x + dx * s, y); ctx.line_to(x + dx * s, y - 60 * s); ctx.stroke()
    ctx.move_to(x + 40 * s, y - 60 * s); ctx.line_to(x + 48 * s, y - 150 * s); ctx.stroke()
    ctx.move_to(x - 40 * s, y - 60 * s); ctx.line_to(x - 32 * s, y - 150 * s); ctx.stroke()
    ctx.rectangle(x - 50 * s, y - 68 * s, 100 * s, 12 * s); ctx.fill()
    for k in range(4):
        yy = y - (85 + k * 18) * s; ctx.move_to(x - 36 * s, yy); ctx.line_to(x + 44 * s, yy); ctx.set_line_width(4 * s); ctx.stroke()
    ctx.move_to(x - 40 * s, y - 25 * s); ctx.line_to(x + 40 * s, y - 25 * s); ctx.stroke()

def oldman(ctx, x, y, s, col, ember=False, hat=True):
    # ông già ngồi ghế đẩu, đội nón, lưng hơi còng, tay đưa điếu thuốc
    ctx.set_source_rgba(*hexc(col))
    ctx.rectangle(x - 30 * s, y - 50 * s, 60 * s, 8 * s); ctx.fill()  # ghế đẩu
    ctx.rectangle(x - 26 * s, y - 50 * s, 6 * s, 50 * s); ctx.fill(); ctx.rectangle(x + 20 * s, y - 50 * s, 6 * s, 50 * s); ctx.fill()
    ctx.move_to(x - 25 * s, y - 55 * s); ctx.curve_to(x - 35 * s, y - 120 * s, x - 15 * s, y - 175 * s, x + 10 * s, y - 185 * s)
    ctx.curve_to(x + 40 * s, y - 170 * s, x + 45 * s, y - 110 * s, x + 30 * s, y - 55 * s); ctx.close_path(); ctx.fill()  # thân
    ctx.move_to(x + 20 * s, y - 60 * s); ctx.line_to(x + 75 * s, y - 62 * s); ctx.line_to(x + 80 * s, y - 2 * s); ctx.line_to(x + 66 * s, y); ctx.line_to(x + 62 * s, y - 50 * s); ctx.line_to(x + 15 * s, y - 45 * s); ctx.close_path(); ctx.fill()  # chân
    ctx.arc(x + 14 * s, y - 205 * s, 22 * s, 0, 6.3); ctx.fill()  # đầu
    if hat: ctx.move_to(x - 40 * s, y - 214 * s); ctx.line_to(x + 14 * s, y - 252 * s); ctx.line_to(x + 68 * s, y - 214 * s); ctx.close_path(); ctx.fill()  # nón lá
    else: ctx.arc(x + 14 * s, y - 214 * s, 22 * s, 3.3, 6.1); ctx.fill()
    ctx.set_line_width(12 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x + 20 * s, y - 160 * s); ctx.line_to(x + 55 * s, y - 120 * s); ctx.line_to(x + 42 * s, y - 192 * s); ctx.stroke()  # tay đưa lên miệng
    if ember:
        rg = cairo.RadialGradient(x + 44 * s, y - 196 * s, 0, x + 44 * s, y - 196 * s, 14 * s)
        rg.add_color_stop_rgba(0, 1, .55, .2, 1); rg.add_color_stop_rgba(1, 1, .4, .1, 0); ctx.set_source(rg); ctx.arc(x + 44 * s, y - 196 * s, 14 * s, 0, 6.3); ctx.fill()

def sign(ctx, x, y, s, col, paper, text='VÁ XE'):
    ctx.set_source_rgba(*hexc(col)); ctx.set_line_width(5 * s); ctx.move_to(x, y); ctx.line_to(x, y - 90 * s); ctx.stroke()
    ctx.set_source_rgba(*hexc(paper)); ctx.rectangle(x - 60 * s, y - 135 * s, 120 * s, 55 * s); ctx.fill()
    ctx.set_source_rgba(*hexc(col)); ctx.select_font_face('DejaVu Sans', 0, 1); ctx.set_font_size(30 * s)
    ex = ctx.text_extents(text); ctx.move_to(x - ex[2] / 2 - ex[0], y - 96 * s); ctx.show_text(text)

def pump(ctx, x, y, s, col):
    ctx.set_source_rgba(*hexc(col)); ctx.rectangle(x - 8 * s, y - 110 * s, 16 * s, 110 * s); ctx.fill()
    ctx.rectangle(x - 30 * s, y - 6 * s, 60 * s, 6 * s); ctx.fill(); ctx.rectangle(x - 26 * s, y - 122 * s, 52 * s, 8 * s); ctx.fill()
    ctx.set_line_width(4 * s); ctx.move_to(x + 8 * s, y - 30 * s); ctx.curve_to(x + 60 * s, y - 20 * s, x + 50 * s, y, x + 90 * s, y - 4 * s); ctx.stroke()

def toolbox(ctx, x, y, s, col):
    ctx.set_source_rgba(*hexc(col)); ctx.rectangle(x - 45 * s, y - 40 * s, 90 * s, 40 * s); ctx.fill()
    ctx.set_line_width(5 * s); ctx.arc(x, y - 40 * s, 18 * s, 3.14, 6.28); ctx.stroke()

def wheel(ctx, cx, cy, r, s):
    ctx.set_line_width(5 * s); ctx.arc(cx, cy, r, 0, 6.3); ctx.stroke()
    for k in range(8):
        a = k * 0.785; ctx.set_line_width(1.2 * s); ctx.move_to(cx, cy); ctx.line_to(cx + r * math.cos(a), cy + r * math.sin(a)); ctx.stroke()

def bicycle(ctx, x, y, s, col, flat=False):
    ctx.set_source_rgba(*hexc(col)); r = 55 * s
    wheel(ctx, x - 80 * s, y - r, r, s); wheel(ctx, x + 80 * s, y - r, r, s)
    ctx.set_line_width(6 * s)
    a = (x - 80 * s, y - r); b = (x + 80 * s, y - r); c = (x - 5 * s, y - r); d = (x - 25 * s, y - r - 75 * s); e = (x + 60 * s, y - r - 75 * s)
    ctx.move_to(*a); ctx.line_to(*d); ctx.line_to(*c); ctx.line_to(*a); ctx.stroke()
    ctx.move_to(*d); ctx.line_to(*e); ctx.line_to(*c); ctx.stroke(); ctx.move_to(*e); ctx.line_to(*b); ctx.stroke()
    ctx.move_to(e[0] - 10 * s, e[1] - 25 * s); ctx.line_to(e[0] + 22 * s, e[1] - 30 * s); ctx.stroke()
    ctx.rectangle(d[0] - 22 * s, d[1] - 10 * s, 44 * s, 9 * s); ctx.fill()  # yên
    ctx.rectangle(a[0] - 10 * s, d[1] + 18 * s, 75 * s, 6 * s); ctx.fill()  # baga sau

def walker(ctx, x, y, s, col, bag=False):
    ctx.set_source_rgba(*hexc(col))
    ctx.arc(x, y - 175 * s, 20 * s, 0, 6.3); ctx.fill()
    ctx.move_to(x - 22 * s, y - 150 * s); ctx.line_to(x + 22 * s, y - 150 * s); ctx.line_to(x + 18 * s, y - 80 * s); ctx.line_to(x - 18 * s, y - 80 * s); ctx.close_path(); ctx.fill()
    ctx.set_line_width(12 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - 8 * s, y - 85 * s); ctx.line_to(x - 22 * s, y - 2 * s); ctx.stroke(); ctx.move_to(x + 8 * s, y - 85 * s); ctx.line_to(x + 20 * s, y - 2 * s); ctx.stroke()
    ctx.move_to(x + 15 * s, y - 140 * s); ctx.line_to(x + 60 * s, y - 120 * s); ctx.stroke()

def car(ctx, x, y, s, col, glass):
    ctx.set_source_rgba(*hexc(col))
    ctx.move_to(x - 230 * s, y - 40 * s); ctx.line_to(x - 220 * s, y - 95 * s); ctx.line_to(x - 120 * s, y - 110 * s); ctx.line_to(x - 60 * s, y - 165 * s); ctx.line_to(x + 90 * s, y - 165 * s); ctx.line_to(x + 160 * s, y - 108 * s); ctx.line_to(x + 225 * s, y - 95 * s); ctx.line_to(x + 235 * s, y - 40 * s); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*hexc(glass)); ctx.move_to(x - 105 * s, y - 112 * s); ctx.line_to(x - 55 * s, y - 155 * s); ctx.line_to(x + 10 * s, y - 155 * s); ctx.line_to(x + 10 * s, y - 112 * s); ctx.close_path(); ctx.fill()
    ctx.move_to(x + 22 * s, y - 112 * s); ctx.line_to(x + 22 * s, y - 155 * s); ctx.line_to(x + 85 * s, y - 155 * s); ctx.line_to(x + 140 * s, y - 112 * s); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*hexc(col))
    for dx in (-140, 140): ctx.arc(x + dx * s, y - 35 * s, 40 * s, 0, 6.3); ctx.fill()

def save(s, name): s.write_to_png(OUT + name + '.png')

# ---------- bộ màu theo cảnh ----------
P = {
 'dawn':   dict(sky=[(0, '#2b3a5c'), (0.45, '#c98f7a'), (0.75, '#f2c39a'), (1, '#f6d8b8')], sun=(1500, 560), sunc='#ffe2b8', far='#8d7f8f', mid='#5f5466', land='#3a2f36', road='#6b5552', sil='#1f171b', mist='#f3d4c0'),
 'morning':dict(sky=[(0, '#7fa6c9'), (0.55, '#e9c9a1'), (1, '#f4dcc0')], sun=(450, 300), sunc='#fff1d0', far='#9aa1a8', mid='#6f7466', land='#3f3a2c', road='#8a7258', sil='#231b14', mist='#f4e6d2'),
 'dusk':   dict(sky=[(0, '#1d1f3a'), (0.4, '#6b3a5b'), (0.7, '#d0704a'), (1, '#f0a35e')], sun=(1600, 640), sunc='#ffb46b', far='#5a3448', mid='#3c2236', land='#22141f', road='#3f2a2a', sil='#120a0f', mist='#e08b62'),
 'night':  dict(sky=[(0, '#05070f'), (0.6, '#141c33'), (1, '#2c2d4a')], sun=(1700, 220), sunc='#e8ecff', far='#1c2238', mid='#141a2b', land='#0d111c', road='#1b2030', sil='#05070c', mist='#3a4566'),
 'rain':   dict(sky=[(0, '#8b9197'), (0.6, '#b9bcbd'), (1, '#d3d3cf')], sun=None, sunc='#ffffff', far='#a3a7a8', mid='#868a8b', land='#4d5152', road='#6b6e6d', sil='#2b2e30', mist='#e6e6e2'),
 'sepia':  dict(sky=[(0, '#6b5a43'), (0.6, '#c9ad85'), (1, '#e6d2ae')], sun=(600, 380), sunc='#fff0cc', far='#a8916f', mid='#86704f', land='#4e3f2b', road='#8d7656', sil='#2b2116', mist='#efe0c2'),
 'city':   dict(sky=[(0, '#26354a'), (0.6, '#7d8ea3'), (1, '#b8c2cc')], sun=None, sunc='#ffffff', far='#56657a', mid='#3e4b5e', land='#252d3a', road='#3b4250', sil='#0f141c', mist='#c5ccd4'),
 'gold':   dict(sky=[(0, '#3c4f7a'), (0.4, '#d99b6a'), (0.75, '#ffd39a'), (1, '#ffe8c4')], sun=(1180, 520), sunc='#fff0c8', far='#b48c7c', mid='#7b5d58', land='#3b2a28', road='#7a5c4c', sil='#1c1210', mist='#ffe0be'),
}

def background(name, pal, stars=0, hills=True, road=True, trees=True):
    s, ctx = surf(); p = P[pal]
    sky(ctx, p['sky'], p['sun'], p['sunc'], stars=stars)
    if hills:
        ridge(ctx, 700, 90, p['far'], 3, a=0.9); mist(ctx, 690, 120, p['mist'], 0.35)
        ridge(ctx, 800, 70, p['mid'], 7); mist(ctx, 800, 90, p['mist'], 0.25)
    if trees:
        tree(ctx, 1780, 690, 1.2, p['land']); tree(ctx, 1950, 640, 1.5, p['land'])
    if road: slope(ctx, p['land'], p['road'], p['mist'])
    save(s, 'bg_' + name)

def stall(name, pal, man=True, chair_x=860, ember=True, people=None, empty_glow=False):
    s, ctx = surf(); p = P[pal]; c = p['sil']
    gy = 1000  # mặt đất ở chỗ quán (trên dốc trái)
    umbrella(ctx, 600, gy, 1.25, c, p['mid'])
    sign(ctx, 330, gy + 10, 1.25, c, p['mist'])
    toolbox(ctx, 470, gy + 6, 1.2, c); pump(ctx, 760, gy + 4, 1.2, c)
    chair(ctx, chair_x, gy, 1.25, c)
    if man: oldman(ctx, 600, gy, 1.25, c, ember)
    for (px, kind) in (people or []):
        if kind == 'sit': oldman(ctx, px, gy, 1.2, c, False, hat=False)
    if empty_glow:
        rg = cairo.RadialGradient(chair_x, gy - 90, 0, chair_x, gy - 90, 180); col = hexc(p['sunc'])
        rg.add_color_stop_rgba(0, col[0], col[1], col[2], 0.35); rg.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
        ctx.set_source(rg); ctx.paint()
        chair(ctx, chair_x, gy, 1.25, c)
    save(s, 'st_' + name)

def basin(name, pal):
    # cận cảnh chậu nước + ruột xe: nền trơn ấm, chậu nhôm ở giữa
    s, ctx = surf(); p = P[pal]
    g = cairo.RadialGradient(W / 2, H * 0.55, 50, W / 2, H * 0.55, 1300)
    a, b = hexc(p['mist']), hexc(p['land'])
    g.add_color_stop_rgba(0, *a); g.add_color_stop_rgba(1, *b); ctx.set_source(g); ctx.paint()
    cx, cy, rx, ry = W / 2, 760, 620, 190
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1, ry / rx)
    gg = cairo.LinearGradient(-rx, 0, rx, 0); gg.add_color_stop_rgba(0, .55, .56, .57, 1); gg.add_color_stop_rgba(0.5, .85, .86, .86, 1); gg.add_color_stop_rgba(1, .45, .46, .47, 1)
    ctx.set_source(gg); ctx.arc(0, 0, rx + 26, 0, 6.3); ctx.fill()
    wg = cairo.RadialGradient(0, 0, 50, 0, 0, rx); wg.add_color_stop_rgba(0, .55, .7, .72, 1); wg.add_color_stop_rgba(1, .22, .32, .36, 1)
    ctx.set_source(wg); ctx.arc(0, 0, rx, 0, 6.3); ctx.fill()
    ctx.restore()
    # thành chậu phía trước
    ctx.set_source_rgba(.38, .39, .40, 1); ctx.move_to(cx - rx - 26, cy); ctx.curve_to(cx - rx, cy + 330, cx + rx, cy + 330, cx + rx + 26, cy)
    ctx.curve_to(cx + rx, cy + ry + 40, cx - rx, cy + ry + 40, cx - rx - 26, cy); ctx.fill()
    # ruột xe đen cong nhúng một nửa
    ctx.save(); ctx.translate(cx, cy - 40); ctx.scale(1, 0.42)
    ctx.set_line_width(70); ctx.set_source_rgba(.07, .06, .06, 1); ctx.arc(0, 0, 480, 3.25, 6.17); ctx.stroke()
    ctx.set_line_width(10); ctx.set_source_rgba(1, 1, 1, .12); ctx.arc(0, -18, 480, 3.4, 6.0); ctx.stroke()
    ctx.restore()
    save(s, 'basin_' + name)

def kid(name):
    s, ctx = surf(); p = P['sepia']; c = p['sil']
    bicycle(ctx, 1150, 1005, 1.1, c); walker(ctx, 980, 1010, 0.9, c)
    save(s, 'kid_' + name)

def sprite(fn, w, h, name, *a):
    s, ctx = surf(w, h); fn(ctx, *a); s.write_to_png(OUT + 'sp_' + name + '.png')

if __name__ == '__main__':
    background('dawn', 'dawn'); stall('dawn', 'dawn', man=False, ember=False)
    background('morning', 'morning'); stall('morning', 'morning')
    background('dusk', 'dusk'); stall('dusk', 'dusk'); stall('dusk_empty', 'dusk', man=False, empty_glow=True)
    background('night', 'night', stars=260); stall('night', 'night', man=True)
    background('rain', 'rain', trees=True);
    background('sepia', 'sepia'); kid('sepia')
    background('city', 'city', hills=True, trees=False)
    background('gold', 'gold'); stall('gold_two', 'gold', people=[(1000, 'sit')]); stall('gold_empty', 'gold', man=False, empty_glow=True)
    stall('morning_empty', 'morning', man=False, empty_glow=True)
    basin('warm', 'morning'); basin('dusk', 'dusk'); basin('gold', 'gold')
    # sprites động
    sprite(lambda ctx: (walker(ctx, 260, 330, 1.0, P['morning']['sil']), bicycle(ctx, 420, 330, 1.0, P['morning']['sil'])), 560, 340, 'walkbike_morning')
    sprite(lambda ctx: (walker(ctx, 120, 330, 1.0, P['rain']['sil']), bicycle(ctx, 280, 330, 1.0, P['rain']['sil'])), 420, 340, 'walkbike_rain')
    sprite(lambda ctx: car(ctx, 250, 200, 1.0, P['city']['sil'], '#4a5a70'), 500, 210, 'car_city')
    sprite(lambda ctx: car(ctx, 250, 200, 1.0, P['gold']['sil'], '#6b5048'), 500, 210, 'car_gold')
    sprite(lambda ctx: walker(ctx, 40, 200, 1.0, P['gold']['sil']), 100, 210, 'walker_gold')
    print('ok')
