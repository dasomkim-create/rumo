"""인쇄용 집 PDF (다솜님 12/1, art/rumo-print-v2.pdf) → 새 박스(200 × 220 × 178) 인쇄 PDF.
1쪽: 박스 전개도는 resize_box.py 결과(SVG)로 바꿔 끼움.
2~4쪽: 바뀐 부품만 원본 PDF에서 지우고(벡터 그대로 제거) kitgeo 원본으로 새로 그려 같은 자리에 얹어요
       (트레이 · 아치 A1 · 선반 D1·D2 · 고정 고리 E · 칸막이 C1). 리브 F · 문패 · 굴뚝 · 캡 · 뼈 · 네잎 · 리본은 원본 그대로.
  python3 tools/sync/kit_parts_sheet.py <box dieline svg> <out.pdf>"""
import os, sys, math
from svgelements import SVG, Shape, Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
import kitgeo as K
HERE = os.path.dirname(os.path.abspath(__file__))
PT = 72 / 25.4
PW, PH = 907.89, 1256.55
CUT, BOARD, FOLD, MUTE = '#d91682', '#fbfbfc', '#1d95d4', '#878d96'
FONT = 'Pretendard, Apple SD Gothic Neo, sans-serif'

def src_elems(n):
    out = []
    for e in SVG.parse(os.path.join(HERE, 'art', f'rumo-kit-parts-v2-p{n}.svg'), reify=True).elements():
        if not isinstance(e, Shape): continue
        bb = e.bbox()
        if not bb: continue
        d = Path(e).d()
        if not d: continue
        f = None if e.fill is None or e.fill.value is None else e.fill.hex[:7]
        s = None if e.stroke is None or e.stroke.value is None else e.stroke.hex[:7]
        if s and s.lower() == '#ffffff' and (bb[2] - bb[0]) / PT > 300: continue     # 페이지 테두리
        a = f'fill="{f or "none"}"'
        if 'evenodd' in str(e.values.get('fill-rule', '')): a += ' fill-rule="evenodd"'
        if s: a += f' stroke="{s}" stroke-width="{float(e.stroke_width or 1):.3f}" stroke-linejoin="round"'
        out.append(([v / PT for v in bb], f'<path d="{d}" {a}/>'))
    return out

def keep(elems, drop):
    """drop: 지울 부품 영역(mm) — 도형 bbox 가운데가 들어가면 뺌"""
    res = []
    for (x0, y0, x1, y1), svg in elems:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(a <= cx <= c and b <= cy <= d for a, b, c, d in drop): continue
        res.append(svg)
    return res

def pd(geom, ox, oy, flip=True):
    """shapely 도형(로컬 mm, y 위) → path d (페이지 pt). 페이지 y = oy - y"""
    gs = geom.geoms if hasattr(geom, 'geoms') else [geom]
    d = []
    for g in gs:
        for ring in [g.exterior] + list(g.interiors):
            pts = list(ring.coords)[:-1]
            d.append('M' + ' L'.join(f'{(ox + x) * PT:.2f} {(oy - y) * PT:.2f}' for x, y in pts) + 'Z')
    return ' '.join(d)
def part(geom, ox, oy, fill=BOARD):
    return f'<path d="{pd(geom, ox, oy)}" fill="{fill}" fill-rule="evenodd" stroke="{CUT}" stroke-width="1.417" stroke-linejoin="round"/>'
def poly(o, h=()): return Polygon(o, [list(x) for x in h]).buffer(0)
def text(x, y, t, size=4.2, c=MUTE, w=600, anchor='middle'):
    return f'<text x="{x * PT:.2f}" y="{y * PT:.2f}" font-family="{FONT}" font-size="{size * PT:.2f}" font-weight="{w}" fill="{c}" text-anchor="{anchor}">{t}</text>'
def rectp(x, y, w, h, c): return f'<rect x="{x * PT:.2f}" y="{y * PT:.2f}" width="{w * PT:.2f}" height="{h * PT:.2f}" fill="{c}"/>'

def tray_geom():
    body = unary_union([K.center_panel(), K.wing_L(), K.wing_R(), Polygon([(-K.TRAY_CW, -K.TRAY_BASE), (K.TRAY_CW, -K.TRAY_BASE), (K.TRAY_CW, 0), (-K.TRAY_CW, 0)])])
    holes = [K.tray_window(), K.tray_circle()] + K.tray_holes()
    for x in (-(K.TRAY_CW - 10), K.TRAY_CW - 10): holes.append(Polygon(K.rect(x - K.SLOT / 2, 30, x + K.SLOT / 2, 45)))     # E 고리 홈
    for x in (-20, 20):
        for y1, y2 in ((30, 40), (66, 76)): holes.append(Polygon(K.rect(x - K.SLOT / 2, -y2, x + K.SLOT / 2, -y1)))           # 리모컨 리브 F 홈
    return body.difference(unary_union(holes))

def page2():
    out = []
    cx, fy = 160, 222                  # 트레이 가운데 · 접는 선(바닥판 경계) 높이
    out.append(part(tray_geom(), cx, fy))
    cols = ['#c7cbd1', '#ffffff', '#c7cbd1', '#ffffff', '#cadb51', '#ffffff', '#8ba1d2', '#ffffff', '#c7cbd1', '#ffffff', '#c7cbd1']
    n = len(cols); w = 2 * K.TRAY_CW / n
    for i, c in enumerate(cols): out.append(rectp(cx - K.TRAY_CW + i * w, fy - 10, w + 0.05, 10, c))     # 다솜님 띠 (대문 아랫단)
    out.append(f'<line x1="{(cx - K.TRAY_CW) * PT:.2f}" y1="{fy * PT:.2f}" x2="{(cx + K.TRAY_CW) * PT:.2f}" y2="{fy * PT:.2f}" stroke="{FOLD}" stroke-width="0.5"/>')
    out.append(text(cx, fy - 80, '대문 · 루모 창'))
    out.append(text(cx + K.REMOTE_AT[0], fy - K.REMOTE_AT[1] + 1.5, '리모컨 창'))
    return out

def page3():
    out = []
    a1 = poly(*K.A1()); out.append(part(a1, 22, 26.2 + K.A1_CAP))                       # 왼쪽 위
    sh = poly(*K.SHELF())
    for x in (180, 245): out.append(part(sh, x, 26.2 + 197))     # 탭 포함 x-10 ~ x+51
    br = poly(*K.BRACKET())
    for y in (250.2, 275.2): out.append(part(br, 239.6, y))
    out.append(part(poly(*K.CAP()), 221.6, 291.1 + 40, '#dee0e5'))   # 굴뚝 캡: 리본 홈 1T용으로 좁힘 (다솜님 회색 그대로)
    return out

def page4():
    c1 = poly(*K.C1()); return [part(c1, 75.1, 185.9 + K.DIV_H)]

def arch_poly(hw, y0, y1, n=32):
    sp = y1 - hw
    return Polygon([(-hw, y0), (hw, y0), (hw, sp)] + [(hw * math.cos(math.pi * k / n), sp + hw * math.sin(math.pi * k / n)) for k in range(1, n)] + [(-hw, sp)])

def page5():
    """원본 PDF에 없던 부품 — 받침 블록 · 왼문 창틀 (새 크기)."""
    from shapely.geometry import box as sbox
    out = [text(20, 22, '받침 블록 · 창틀 — 새 박스(200) 크기', 6, '#2b2e33', 700, 'start'),
           text(20, 30, '받침 블록 104 × 152: 바닥판 1장(4T) + 발 홈판 2장(5T)을 겹쳐 붙여요 · 바닥 매트는 1쪽 안쪽면에 있어요', 3.6, MUTE, 500, 'start')]
    hw, hd = K.PLW / 2, K.PLD / 2
    plate = sbox(-hw, -hd, hw, hd)
    holes = unary_union([sbox(x - 16, z - h / 2, x + 16, z + h / 2) for x in (-32, 32) for z, h in ((-58, 42), (55, 40))])
    for i, (g, nm) in enumerate([(plate, '바닥판 · 4T'), (plate.difference(holes), '발 홈판 · 5T ①'), (plate.difference(holes), '발 홈판 · 5T ②')]):
        cx = 20 + hw + (i % 2) * (K.PLW + 14); cy = 45 + hd + (i // 2) * (K.PLD + 20)
        out.append(part(g, cx, cy)); out.append(text(cx, cy + hd + 7, nm, 3.8))
    k = 100 / 135                                    # 왼문 창: 문 그림과 같은 배율
    outer, inner = arch_poly(35 * k, 0, 82 * k), arch_poly(28 * k, 6 * k, 78 * k)
    bars = unary_union([sbox(-1.5, 0, 1.5, 82 * k), sbox(-30 * k, 43 * k - 3, 30 * k, 43 * k)]).intersection(inner)
    win = unary_union([outer.difference(inner), bars])
    cx, cy = 20 + 2 * (K.PLW + 14) + 35 * k, 45 + 82 * k
    out.append(part(win, cx, cy)); out.append(text(cx, cy + 7, f'창틀 · 1T · {70*k:.0f} × {82*k:.0f}', 3.8))
    out.append(part(arch_poly(28 * k + 1.5, 0, 72 * k + 1.5), cx, cy + 90 - 6 * k))
    out.append(text(cx, cy + 97, '덧창 · 3T (문 구멍 + 1.5)', 3.8))
    return out

# 원본에서 지울 영역 (mm) — 이 사각형에 닿는 벡터·글자를 지워요 (리브 F1 꼭짓점은 피해서)
ERASE = {2: [(26, 24, 292, 336)], 3: [(44, 24, 290, 280), (221, 290, 262, 332)], 4: [(74, 184, 274, 383)]}
def write(path, body, bg=True):
    open(path, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW / PT:.2f}mm" height="{PH / PT:.2f}mm" viewBox="0 0 {PW} {PH}">'
                          + (f'<rect width="{PW}" height="{PH}" fill="#ffffff"/>' if bg else '') + ''.join(body) + '</svg>')

def build(box_svg, out_pdf):
    import pymupdf, subprocess, tempfile
    src = pymupdf.open(os.path.join(HERE, 'art', 'rumo-print-v2.pdf'))
    doc = pymupdf.open()
    tmp = tempfile.mkdtemp()
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', os.path.join(tmp, 'box.pdf'), box_svg], check=True)
    doc.insert_pdf(pymupdf.open(os.path.join(tmp, 'box.pdf')))
    for n, fn in ((2, page2), (3, page3), (4, page4)):
        doc.insert_pdf(src, from_page=n - 1, to_page=n - 1)
        pg = doc[-1]
        for x0, y0, x1, y1 in ERASE[n]:
            pg.add_redact_annot(pymupdf.Rect(x0 * PT, y0 * PT, x1 * PT, y1 * PT), fill=False)
        pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        sv = os.path.join(tmp, f'p{n}.svg'); write(sv, fn(), bg=False)
        subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', sv[:-4] + '.pdf', sv], check=True)
        pg.show_pdf_page(pg.rect, pymupdf.open(sv[:-4] + '.pdf'), 0)
    pg = doc.new_page(width=PW, height=PH)
    sv = os.path.join(tmp, 'p5.svg'); write(sv, page5(), bg=False)
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', sv[:-4] + '.pdf', sv], check=True)
    pg.show_pdf_page(pg.rect, pymupdf.open(sv[:-4] + '.pdf'), 0)
    doc.set_metadata({'title': 'RUMO 인쇄용 집 — 200 × 220 × 178', 'creator': 'rumo-brand tools/sync/kit_parts_sheet.py'})
    doc.save(out_pdf, garbage=3, deflate=True); print('wrote', out_pdf, len(doc), 'pages')

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
