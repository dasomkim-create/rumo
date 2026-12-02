"""새 크기 박스 전개도(resize_box.py, 다솜님 12/1 그래픽)를 면마다 잘라 v8 3D 박스 텍스처로 구워요.
칼선 · 접는 선 · 회색 안내 글자 · 홈 표시는 빼고, 인쇄되는 그림만 남겨요.
  python3 tools/sync/box_tex.py <v8 index.html>   → 같은 파일의 /*BOXTEX*/ 자리를 갈아 끼워요
좌표: 전개도 world(mm) — 뒷벽 아래 가운데 = (0,0), 위가 +y. 바깥면 시트는 좌우가 뒤집혀 있어요."""
import sys, os, re, io, json, base64, math, subprocess, tempfile
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'art', 'rumo-print-dieline.svg')
import kitgeo as K
W, D, H, R, FIN = K.BW, K.BD, K.BH, K.BR, 70         # 12/2 새 크기 200 × 220 × 178 (꼭대기 236)
HW = W / 2
S = math.hypot(HW, R)
PT = 1.0                                             # resize_box.py 그림 전용 SVG는 단위가 mm
def _art_svg():
    import resize_box as RB
    d = tempfile.mkdtemp(); p = os.path.join(d, 'art.svg')
    os.environ['ART_ONLY'] = '1'; RB.ART_ONLY = True
    OX, OY1, OY2, _, _ = RB.build(p)
    return p, OX, OY1, OY2
SRC, OX, OY_OUT, OY_IN = None, 0, 0, 0
PXMM = float(os.environ.get('PXMM', 8))             # 텍스처 해상도 (px/mm)

FACES_OUT = {   # 이름: world 사각형 (x0, y0, x1, y1)
    'back': (-HW, 0, HW, H + R), 'floor': (-HW, -D, HW, 0),
    'side1': (-HW - D, 0, -HW, H), 'side2': (HW, 0, HW + D, H),
    'roof1': (-HW - D, H, -HW, H + S), 'roof2': (HW, H, HW + D, H + S),
    'fin1': (-HW - D, H + S, -HW, H + S + FIN), 'fin2': (HW, H + S, HW + D, H + S + FIN),
    'doorL': (-HW - D - HW, 0, -HW - D, H + R), 'doorR': (HW + D, 0, HW + D + HW, H + R),
}
FACES_IN = {'doorL_in': (-HW - D - HW, 0, -HW - D, H + R), 'doorR_in': (HW + D, 0, HW + D + HW, H + R), 'mat': (-HW + 4, -216, HW - 4, -4)}

def clean_svg():
    return open(SRC, encoding='utf-8').read()

def render(svg, sheet_box, px):
    pt = PT
    x0, y0, x1, y1 = sheet_box
    vb = f'{x0*pt:.3f} {y0*pt:.3f} {(x1-x0)*pt:.3f} {(y1-y0)*pt:.3f}'
    s = re.sub(r'viewBox="[^"]*"', f'viewBox="{vb}"', svg, count=1)
    s = re.sub(r'(<svg[^>]*?) width="[^"]*" height="[^"]*"', r'\1', s, count=1)
    s = re.sub(r'<svg ', f'<svg width="{px[0]}" height="{px[1]}" ', s, count=1)
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.svg', 'w', encoding='utf-8').write(s)
        subprocess.run(['rsvg-convert', d + '/a.svg', '-o', d + '/a.png'], check=True)
        im = Image.open(d + '/a.png').convert('RGBA'); bg = Image.new('RGBA', im.size, '#FBFBFC'); bg.alpha_composite(im); return bg.convert('RGB')

def bake():
    global SRC, OX, OY_OUT, OY_IN
    SRC, OX, OY_OUT, OY_IN = _art_svg()
    svg = clean_svg(); out = {}
    for faces, outside in ((FACES_OUT, True), (FACES_IN, False)):
        for name, (x0, y0, x1, y1) in faces.items():
            oy = OY_OUT if outside else OY_IN
            if outside: box = (OX - x1, oy - y1, OX - x0, oy - y0)
            else: box = (OX + x0, oy - y1, OX + x1, oy - y0)
            px = (round((x1 - x0) * PXMM), round((y1 - y0) * PXMM))
            im = render(svg, box, px)
            if outside: im = im.transpose(Image.FLIP_LEFT_RIGHT)      # world 방향으로 되돌림
            b = io.BytesIO(); im.save(b, 'WEBP', quality=92, method=6)
            out[name] = {'r': [x0, y0, x1, y1], 'u': 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()}
            if os.environ.get('DUMP'): im.save(os.path.join(os.environ['DUMP'], name + '.png'))
    return out

if __name__ == '__main__':
    tx = bake()
    js = '/*BOXTEX*/const BOXTEX=' + json.dumps(tx, separators=(',', ':')) + ';/*/BOXTEX*/'
    p = sys.argv[1]; s = open(p, encoding='utf-8').read()
    s = re.sub(r'/\*BOXTEX\*/.*?/\*/BOXTEX\*/', lambda m: js, s, flags=re.S)
    open(p, 'w', encoding='utf-8').write(s)
    print('baked', len(tx), 'faces', len(js) // 1024, 'KB')
