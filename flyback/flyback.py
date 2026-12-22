"""COSEL PLA100Fを想定したフライバック変換の模式アニメーション。"""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import math, subprocess, sys
W, H = (1080, 1440)
bg = '#0b192a'
panel = '#132941'
white = '#f3f8ff'
mut = '#afc6db'
grid = '#304860'
a = '#ffb555'
b = '#44e5c4'
c = '#93baff'
off = '#688097'

@lru_cache(None)
def font(n):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', n)

def t(x, y, s, n=32, k=white, r='lm'):
    d.text((x, y), s, font=font(n), fill=k, anchor=r)

def line(p, k=mut, w=4):
    d.line(p, k, w, joint='curve')

def box(x, y, X, Y, k=panel, r=22):
    d.rounded_rectangle((x, y, X, Y), r, k)

def dot(x, y, k, R=7):
    d.ellipse((x - R, y - R, x + R, y + R), fill=k)

def start():
    global im, d
    im = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(im)

def intro(s):
    start()
    t(46, 65, '01   /   入力側                                    AC 100 V   •   60 Hz', 30, c)
    t(45, 155, '交流から直流になるまで', 60)
    for j, (title, sub, col) in enumerate([('交流入力・ノイズフィルタ', '正負に振れる正弦波', c), ('ブリッジ整流', '負の半周期を上に折り返す', a), ('PFC・平滑コンデンサ', '昇圧して、ほぼ一定の直流にする', b)]):
        y = 250 + j * 327
        box(35, y, 1045, y + 288)
        t(65, y + 49, title, 38, col)
        t(1009, y + 49, ['±141 V', '120 Hz', '360 V の例'][j], 30, white, 'rm')
        z = y + [155, 211, 211][j]
        line([(80, z), (1000, z)], off, 2)
        pts = []
        for i in range(921):
            h = i / 920 * 4 * math.pi
            v = math.sin(h)
            pts.append((80 + i, z - [60 * v, 110 * abs(v), 92 - 5 * math.sin(2 * h)][j]))
        line(pts, grid, 6)
        p = min(920, int(s / 6 * 920))
        line(pts[:p + 1], col, 6)
        dot(*pts[p], white, 9)
        t(65, y + 247, sub, 30)
        if j < 2:
            t(540, y + 305, '↓', 30, mut, 'mm')
    t(45, 1282, '横幅 33.3 ms   ｜   各段の電圧を同じ時刻で比較', 30, mut)
    t(45, 1365, '次は、直流を刻む 10 µs の動作を拡大', 39, a)

def vals(u):
    on = u < 0.4
    h = u - 0.4
    return [int(on), 360 if on else -240, 0.2 + 0.4 * u / 0.4 if on else 0, -36 if on else 24, 0 if on else 6 - 4 * h / 0.6, (-2.4 * u if on else -0.96 + 3.6 * h - 2 * h * h / 0.6) * 10 / 0.6 + 8]
start()
for i, (name, high, low, col, lo, hi) in enumerate([('ゲート', 'ON', 'OFF', c, 0, 1), ('一次電圧', '+360 V', '−240 V', a, -240, 360), ('一次電流', '0.6 A', '0 A', a, 0, 0.6), ('二次電圧', '+24 V', '−36 V', b, -36, 24), ('二次電流', '6 A', '0 A', b, 0, 6), ('出力電圧', '+10 mV', '−10 mV', c, -10, 10)]):
    y = 680 + 107 * i
    box(26, y - 50, 1054, y + 50, panel, 12)
    t(44, y, name, 31, col)
    t(294, y - 28, high, 23, mut, 'rm')
    t(294, y + 27, low, 23, mut, 'rm')
    if i == 5:
        t(46, y + 32, '24 V 基準', 19, mut)

    def Y(v):
        return y + 35 - 70 * (v - lo) / (hi - lo)
    for j in range(2):
        x = 320 + j * 350
        d.rectangle((x, y - 45, x + 140, y + 45), '#302d30')
        d.rectangle((x + 140, y - 45, x + 349, y + 45), '#11373b')
    line([(320, Y(0)), (1020, Y(0))], off, 2)
    pts = [(320 + j, Y(vals(j % 350 / 350)[i])) for j in range(701)]
    line(pts, col, 5)
    if i == 0:
        plots = []
    plots.append((pts, col))
for i in range(2):
    x = 320 + 350 * i
    t(x + 70, 601, 'ON', 25, a, 'mm')
    t(x + 245, 601, 'OFF', 25, b, 'mm')
for x, h in zip([320, 460, 670, 810, 1020], [0, 4, 10, 14, 20]):
    t(x, 1298, str(h), 26, mut, 'mm')
t(45, 1298, '時間（µs）', 25, mut)
t(42, 1355, 'PLA100F を想定した理想波形  ｜  連続電流モード・100 kHz の例', 27, mut)
t(42, 1401, '巻線電圧は上端を＋基準に表示。出力のリップルは拡大。', 26, mut)
base = im.copy()

def flow(path, k, s):
    dist = s * 100 % 54
    for (x, y), (X, Y) in zip(path, path[1:]):
        l = math.hypot(X - x, Y - y)
        while dist < l:
            dot(x + (X - x) * dist / l, y + (Y - y) * dist / l, k, 6)
            dist += 54
        dist -= l

def coil(x, sg):
    return [(x + sg * 19 * math.sin(math.pi * j / 10), 257 + 28 * m + 14 * (1 - math.cos(math.pi * j / 10))) for m in range(4) for j in range(11)]

def main(s):
    global d, im
    im = base.copy()
    d = ImageDraw.Draw(im)
    u = round(s / 10, 7) % 1
    on = u < 0.4
    col = a if on else b
    t(40, 45, '02   /   フライバック変換', 32, c)
    t(1040, 45, '1 周期 10 µs を 10 秒で再生', 27, mut, 'rm')
    t(40, 117, 'ON    磁気エネルギーを蓄える' if on else 'OFF    二次側に電流が流れる', 48, col)
    box(25, 170, 1055, 478)
    A = a if on else off
    B = off if on else b
    line([(100, 281), (100, 231), (392, 231), (392, 257)], A, 6)
    line([(392, 369), (392, 431), (100, 431), (100, 367)], A, 6)
    d.ellipse((57, 281, 143, 367), outline=A, width=5)
    t(100, 304, '+', 29, white, 'mm')
    t(100, 340, '−', 29, white, 'mm')
    t(235, 195, '一次側', 26, a, 'mm')
    t(231, 277, 'DC 360 V', 28)
    for x, k, sg in [(392, A, 1), (521, B, -1)]:
        for m in range(4):
            line([(x + sg * 19 * math.sin(math.pi * j / 24), 257 + 28 * m + 14 * (1 - math.cos(math.pi * j / 24))) for j in range(25)], k, 5)
    dot(372, 261, white)
    dot(542, 366, white)
    for x in [449, 464]:
        line([(x, 244), (x, 384)], mut, 6)
    d.rectangle((196, 387, 340, 471), panel)
    line([(196, 431), (226, 431)], A, 6)
    line([(311, 431), (341, 431)], A, 6)
    line([(226, 431), (311, 431 if on else 397)], A, 6)
    for x in [226, 311]:
        dot(x, 431, white)
    t(261, 363, 'MOSFET', 25, A, 'mm')
    line([(521, 257), (521, 231), (615, 231)], B, 6)
    line([(653, 231), (792, 231)], B, 6)
    d.polygon([(607, 210), (607, 252), (653, 231)], B)
    line([(653, 208), (653, 254)], B, 6)
    t(639, 275, '遮断' if on else '導通', 26, B, 'mm')
    t(845, 195, '二次側', 26, b, 'mm')
    line([(521, 369), (521, 431), (792, 431)], B, 6)
    line([(792, 314), (792, 231), (972, 231), (972, 290)], b, 6)
    line([(972, 373), (972, 431), (792, 431), (792, 343)], b, 6)
    for yy in [314, 343]:
        line([(762, yy), (822, yy)], c, 7)
    t(725, 330, 'C', 30, c)
    d.rectangle((951, 290, 993, 373), outline=b, width=5)
    t(914, 329, '負荷', 27, white, 'rm')
    t(878, 267, '24 V', 26, white, 'mm')
    if on:
        flow([(100, 276), (100, 231), (392, 231), *coil(392, 1), (392, 431), (100, 431), (100, 375)], a, s)
    else:
        flow([(521, 431), *coil(521, -1)[::-1], (521, 231), (792, 231)], b, s)
        flow([(792, 431), (521, 431)], b, s)
    flow([(792, 231), (972, 231), (972, 431), (792, 431)], b, s)
    for p in [[(792, 311), (792, 231)], [(792, 431), (792, 347)]]:
        flow(p if on or u > 0.94 else p[::-1], c, s)
    t(41, 532, ('一次電流が増え、出力はコンデンサ C が支える。' if on else '巻線の電圧が反転し、二次側から負荷へ給電する。') if s < 10 else '二次電流はゼロ。C が放電して出力電圧が少し下がる。' if on else '二次電流が負荷電流を上回り、余った分で C を充電。' if u < 0.94 else 'C も給電に参加。', 33, col)
    j = min(699, int(s * 35))
    x = 320 + j
    line([(x, 629), (x, 1265)], white, 3)
    for pts, k in plots:
        dot(*pts[j], bg, 11)
        dot(*pts[j], white, 7)
if __name__ == '__main__':
    fps = 24
    if '--preview' in sys.argv:
        for i in [5, 8, 12, 24]:
            intro(i) if i < 6 else main(i - 6)
            im.resize((540, 720)).save('preview_%s.png' % i)
    else:
        proc = subprocess.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1440 -r 24 -i - -c:v libx264 -threads 5 -preset veryfast -crf 17 -pix_fmt yuv420p -movflags +faststart COSEL_flyback.mp4'.split(), stdin=subprocess.PIPE)
        for i in range(26 * fps):
            s = i / fps
            if s < 6:
                intro(s)
            else:
                main(s - 6)
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
