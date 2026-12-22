"""シングルフォワードの動作モデル。実機の測定値ではありません。"""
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
    t(45, 1365, '次は、直流を刻む 約 7.14 µs の動作を拡大', 39, a)
def flow(path, k, s):
    dist = s * 100 % 54
    for (x, y), (X, Y) in zip(path, path[1:]):
        l = math.hypot(X - x, Y - y)
        while dist < l:
            dot(x + (X - x) * dist / l, y + (Y - y) * dist / l, k, 6)
            dist += 54
        dist -= l

purple='#e3a8ff'
# Ideal CCM: 360 V, Np:Ns:Nd = 6:1:6, 140 kHz, L = 100 µH.
def values(u):
    on=u<.4
    v=60 if on else (-60 if u<.8 else 0)
    current=3 + 36/14*(u-.2) if on else 3 + 24/14*(.7-u)
    return [int(on), v, 60*int(on), 60*int(on)-24, current, 24]

def winding(x,side):
    return [(x+side*17*math.sin(math.pi*i/10),294+30*m-15*math.cos(i*math.pi/10))
            for m in range(4) for i in range(11)]

def diode(x,y,k,up=False):
    def xy(l,h):
        return (x+h,y-l) if up else (x+l,y+h)
    d.polygon([xy(-18,-18),xy(-18,18),xy(16,0)],k)
    line([xy(16,-20),xy(16,20)],k,5)

def traces():
    global base,plots
    start()
    plots=[]
    labels=[('Q1 ゲート','ON','OFF',a,0,1),('二次電圧','+60 V','−60 V',purple,-60,60),
            ('点 A','60 V','0 V',c,0,60),('L1 両端','+36 V','−24 V',c,-24,36),
            ('L1 電流','3.51 A','2.49 A',b,3-18/35,3+18/35),('出力電圧','24 V','0 V',b,0,30)]
    for j,(name,hi,lo,col,m,M) in enumerate(labels):
        y=685+j*105
        box(24,y-48,1056,y+48,panel,12)
        t(42,y,name,30,col)
        t(296,y-22 if j!=5 else y-19,hi,23,mut,'rm')
        t(296,y+29,lo,23,mut,'rm')
        for i in range(2):
            x=320+350*i
            for left,right,color in [(0,140,'#362d29'),(140,280,'#2d2743'),(280,350,'#15393b')]:
                d.rectangle((x+left,y-43,x+right-1,y+43),color)
        def vy(v):
            return y+32-64*(v-m)/(M-m)
        if m<=0:
            line([(320,vy(0)),(1020,vy(0))],off,2)
        pts=[(320+i,vy(values(i%350/350)[j])) for i in range(700)]
        line(pts,col,5)
        plots.append(pts)
    for x in [320,670]:
        for u,label,k in [(70,'ON',a),(210,'磁束リセット',purple),(315,'休止',b)]:
            t(x+u,601,label,21,k,'mm')
    for x,label in [(320,'0'),(460,'2.86'),(600,'5.71'),(670,'7.14'),(810,'10.00'),(950,'12.86'),(1020,'14.29')]:
        t(x,1287,label,21,mut,'mm')
    t(45,1287,'時間（µs）',24,mut)
    t(40,1347,'140 kHz  ｜  巻数比 6 : 1  ｜  L1 = 100 µH  ｜  負荷電流 3 A',29,mut)
    t(40,1402,'理想化した連続電流モード。出力の微小なリップルは省略。',27,mut)
    base=im.copy()

def main(s):
    global im,d
    im=base.copy()
    d=ImageDraw.Draw(im)
    u=round((s%10)/10,7)
    phase=0 if u<.4 else (1 if u<.8 else 2)
    on=phase==0
    reset=phase==1
    A=a if on else off
    B=b if not on else off
    P=purple if reset else off
    K=[a,purple,b][phase]
    t(42,46,'02   /   シングルフォワード',31,c)
    t(1038,46,'約 7.14 µs を 10 秒で再生',27,mut,'rm')
    t(40,119,['ON    トランスから負荷へ直接給電','OFF    L1 が給電し、磁束をリセット','OFF    リセット完了後も L1 は給電'][phase],45,K)
    box(25,171,1055,478)
    # Input supply, primary winding and Q1.
    primary=[(89,304),(89,234),(358,234),*winding(358,1),(358,406),(393,406),(393,441),(89,441),(89,363)]
    line(primary,A,5)
    d.rectangle((312,430,390,463),panel)
    line([(312,441),(325,441),(375 if not on else 393,441 if on else 420)],A,5)
    line([(393,441),(405,441)],A,5)
    for x in [325,393]:
        dot(x,441,white)
    for x in [405,419]:
        line([(x,268),(x,411)],mut,5)
    # Reset path carries magnetizing current back to the input.
    recovery=[(89,363),(89,441),(211,441),(211,399),*winding(211,-1)[::-1],(211,234),(89,234),(89,304)]
    line(recovery,P,5)
    if on: line(primary[:3],a,5); line(primary[-2:],a,5)
    diode(211,416,P,True)
    d.ellipse((57,304,121,363),outline=white,width=4)
    t(89,318,'+',24,white,'mm')
    t(89,347,'−',24,white,'mm')
    t(98,269,'360 V',25)
    for x,y,label,k in [(246,328,'Nd',P),(302,328,'Np',A),(494,328,'Ns',A),(157,415,'D3',P),(300,397,'Q1',A)]:
        t(x,y,label,25,k,'mm')
    for x,y in [(226,394),(340,280),(482,280)]:
        dot(x,y,white,6)
    # Secondary: D1 conducts on ON, D2 freewheels on OFF.
    sec=[(620,441),(464,441),*winding(464,-1)[::-1],(464,234),(620,234)]
    free=[(620,441),(620,234)]
    line(sec,A,5)
    line(free,B,5)
    diode(548,234,A)
    diode(620,350,B,True)
    t(531,201,'D1',26,A)
    t(651,351,'D2',26,B)
    choke=[(690+34*m+17-17*math.cos(i*math.pi/12),234-22*math.sin(i*math.pi/12)) for m in range(4) for i in range(13)]
    load=[(620,234),*choke,(976,234),(976,441),(620,441)]
    line(load,b,5)
    dot(620,234,c,9)
    t(612,200,'A',26,c)
    t(742,188,'L1',25,b)
    t(688,268,'+',25,c)
    t(818,268,'−',25,c)
    for yy,zz in [(234,322),(349,441)]:
        line([(864,yy),(864,zz)],b,5)
        line([(838,322),(890,322)],c,6)
        line([(838,349),(890,349)],c,6)
    d.rectangle((955,300,997,369),panel,b,5)
    t(921,389,'負荷',23,b,'mm')
    t(814,334,'Co',23,c,'mm')
    t(914,266,'24 V',26,b)
    if on:
        flow(primary,a,s)
        flow(sec,a,s)
    else:
        flow(free,b,s)
    if reset:
        flow(recovery,purple,s)
    flow(load,b,s)
    caption=[['D1 が導通。L1 に +36 V がかかり、電流が増える。','D2 が導通。D3 は励磁電流を入力側へ戻す。','二次電圧は 0 V。D2 を通る電流は減りながら続く。'],
             ['点 A は 60 V。L1 の両端は 60 − 24 = +36 V。','点 A は 0 V。L1 の両端は 0 − 24 = −24 V。','L1 の電流はゼロにならず、次の ON を迎える。']]
    t(41,531,caption[int(s>=10)][phase],32,K)
    j=min(699,int(s*35+1e-6))
    line([(320+j,634),(320+j,1259)],white,3)
    for pts in plots:
        dot(*pts[j],bg,11)
        dot(*pts[j],white,7)

if __name__=='__main__':
    traces()
    if '--preview' in sys.argv:
        for i in [5,8,12,15,21]:
            intro(i) if i<6 else main(i-6)
            im.save(f'preview_{i}.png')
    else:
        fps=24
        cmd='ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1440 -r 24 -i - -c:v libx264 -threads 5 -preset veryfast -crf 17 -pix_fmt yuv420p -movflags +faststart COSEL_forward.mp4'
        with subprocess.Popen(cmd.split(),stdin=subprocess.PIPE) as proc:
            for i in range(26*fps):
                s=i/fps
                intro(s) if s<6 else main(s-6)
                proc.stdin.write(im.tobytes())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError('FFmpeg failed')
