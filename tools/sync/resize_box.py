"""하우스 박스를 새 크기로: 바닥 가로 200 · 깊이 220 · 지붕 꼭대기 236 (벽 178, 지붕 경사 30° 그대로).
다솜님 일러스트 전개도(art/rumo-print-dieline.svg, 270 기준)의 그림을 면마다 옮겨 새 칼선 위에 앉혀요.
  - 벽 · 문 · 바닥: 비율 그대로 줄여서(작은 쪽 배율) 아래 가운데(벽·문) / 가운데(바닥·측벽)에 맞춤
  - 지붕 체크 · 바닥 매트 · 손잡이 핀: 칸 크기 그대로 두고 새 면 크기로 잘라 냄
  python3 tools/sync/resize_box.py [출력 svg]   → mm 단위, 일러스트에서 열려요"""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ART_ONLY = bool(os.environ.get('ART_ONLY'))
SRC = os.path.join(HERE, 'art', 'rumo-print-dieline.svg')            # 안쪽면(문 안쪽 · 바닥 매트)
SRC_OUT = os.path.join(HERE, 'art', 'rumo-print-dieline-v2-outside.svg')  # 바깥면: 12/1 다솜님 새 그래픽 (인쇄용 집.pdf 1쪽, 270 기준 → 옛 시트 좌표로 맞춤)

# ── 새 치수 (mm)
W, D, TOP = 200, 220, 236
HW = W / 2
R = round(HW * 78 / 135, 2)          # 지붕 경사 그대로 (tan = 78/135)
H = TOP - R
S = math.hypot(HW, R)
FIN, GLUE, T = 70, 15, 3
DX = HW + D + HW                     # 가운데에서 문 끝까지

# ── 예전 치수 (그림을 떼어 올 원본 시트)
oW, oD, oH, oR = 270, 220, 220, 78
oHW = oW / 2; oS = math.hypot(oHW, oR)
oOX = 525.0
oOY1 = 30 + 48 + 10 + oH + oS + FIN
oOY2 = oOY1 + oD + 26 + 10 + oH + oS + FIN
PT = 2948.031 / 1040                 # 원본 svg 단위(pt) / mm

def faces(hw, d, h, r, s):
    """world 사각형 (x0, y0, x1, y1) + 클립 다각형"""
    f = {}
    f['back'] = ((-hw, 0, hw, h + r), [(-hw, 0), (hw, 0), (hw, h), (0, h + r), (-hw, h)])
    f['floor'] = ((-hw, -d, hw, 0), None)
    for sg, k in ((-1, '1'), (1, '2')):
        a, b = sorted((sg * hw, sg * (hw + d)))
        f['side' + k] = ((a, 0, b, h), None)
        f['roof' + k] = ((a, h, b, h + s), None)
        f['fin' + k] = ((a, h + s, b, h + s + FIN), None)
    a, b = hw + d, hw + d + hw
    f['doorR'] = ((a, 0, b, h + r), [(a, 0), (b, 0), (b, h + r), (a, h)])
    f['doorL'] = ((-b, 0, -a, h + r), [(-b, 0), (-a, 0), (-a, h), (-b, h + r)])
    return f
NEWF, OLDF = faces(HW, D, H, R, S), faces(oHW, oD, oH, oR, oS)
# 면별 옮기는 방식: fit(줄임) · crop(크기 그대로 잘라냄), 기준점: b=아래 가운데, c=가운데
MODE_OUT = {'back': ('fit', 'b'), 'floor': ('fit', 'c'), 'side1': ('fit', 'c'), 'side2': ('fit', 'c'), 'roof1': ('crop', 'b'), 'roof2': ('crop', 'b'),
            'fin1': ('crop', 'c'), 'fin2': ('crop', 'c'), 'doorL': ('fit', 'b'), 'doorR': ('fit', 'b')}
MODE_IN = {'doorL': ('fit', 'b'), 'doorR': ('fit', 'b')}
MAT_OLD, MAT_NEW = (-131, -216, 131, -4), (-HW + 4, -216, HW - 4, -4)

def tab_pts(p0, p1, out=GLUE, inset=12):
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = uy, -ux
    a = (x0 + ux * inset + nx * out, y0 + uy * inset + ny * out); b = (x1 - ux * inset + nx * out, y1 - uy * inset + ny * out)
    return [p0, a, b, p1]
def outline_pts():
    hw = HW
    pts = [(-hw, -D), (hw, -D)]
    pts += tab_pts((hw, -D), (hw, 0))
    pts += [(hw + D, 0), (DX, 0), (DX, H + R), (hw + D, H), (hw + D, H + S + FIN), (hw, H + S + FIN), (hw, H)]
    pts += tab_pts((hw, H), (0, H + R))
    pts += tab_pts((0, H + R), (-hw, H))
    pts += [(-hw, H + S + FIN), (-hw - D, H + S + FIN), (-hw - D, H), (-DX, H + R), (-DX, 0), (-hw - D, 0), (-hw, 0)]
    pts += tab_pts((-hw, 0), (-hw, -D))[:-1]
    return pts
GLUE_FOLDS = [((HW, -D), (HW, 0)), ((HW, H), (0, H + R)), ((0, H + R), (-HW, H)), ((-HW, 0), (-HW, -D))]
import kitgeo as _K
SL = _K.SLOT / 2                      # 끼우는 홈 반폭 (키트 폼보드 1T + 여유)
CHIM_X = 52                         # 굴뚝 가운데: 집 가운데에서 오른쪽(지붕 2)으로
def slots():
    out = []
    import kitgeo as K
    for u in (1, K.A1_W - 6): x = K.A1_X0 + u; out.append((x, -K.A1_Z - K.KT - 0.1, x + 5, -K.A1_Z + 0.1, 'A1'))   # 아치 패널 탭 (바닥)
    for z in (30, 150): out.append((K.DIV_X - 0.1, -z - 20, K.DIV_X + K.KT + 0.1, -z, 'C1'))                     # 칸막이 탭 (바닥)
    for z in (42.5, 142.5):                                                                          # 선반 바깥 탭 (측벽 2)
        for y in (T + 67, T + 134): out.append((HW + z, y - 0.1, HW + z + 15, y + K.KT + 0.1, 'D'))
    for z in (22, 134): out.append((HW + z - SL, 30, HW + z + SL, 45, 'E'))              # 리모컨 받침대 고정 고리 (측벽 2)
    slope = S / HW; yc = H + (HW - CHIM_X) * slope
    for z in (137.5, 162.5): out.append((HW + z - SL, yc - 8 * slope, HW + z + SL, yc + 8 * slope, '굴뚝'))
    for bx in (CHIM_X - 12.5, CHIM_X + 12.5):
        y = H + (HW - bx) * slope; out.append((HW + 150 - 8, y - SL * slope, HW + 150 + 8, y + SL * slope, '굴뚝'))
    return out
SIGN_AREA = (-HW - 110, 105, -HW - 20, 145)          # 측벽 1 바깥: 문패 붙이는 자리 (별·구름을 피해서)

# ── 그림 원본: 도형마다 절대 좌표로 풀어서, 어느 면(원본 기준) 위에 있는지로 나눠요.
#    칼선·접는 선 색의 선은 빼고, 판지 바탕·안내 글자·홈 표시는 건너뛰어요.
SKIP_CLS = {'st2', 'st26', 'st62', 'st23', 'st49', 'st63'}
BOARD_FILLS = {'#fbfbfc', '#f3f4f6', '#f7f8fa', '#f6f7f9'}
def art_by_face():
    from svgelements import SVG, Shape, Path, Color
    groups = {}
    srcs = [(SRC, 'i'), (SRC_OUT, 'o')] if os.path.exists(SRC_OUT) else [(SRC, None)]
    for e, only in ((e, only) for f, only in srcs for e in SVG.parse(f, reify=True).elements()):
        if not isinstance(e, Shape): continue
        cls = (e.values.get('class') or '').split()
        if SKIP_CLS & set(cls): continue
        try: bb = e.bbox()
        except Exception: continue
        if not bb: continue
        x0, y0, x1, y1 = [v / PT for v in bb]
        if x1 - x0 > 300 or y1 - y0 > 330: continue
        fill = None if e.fill is None or e.fill.value is None else e.fill.hex.lower()
        strk = None if e.stroke is None or e.stroke.value is None else e.stroke.hex.lower()
        if strk and strk[:7] in ('#ec008c', '#00a0e9'): strk = None
        if fill and fill[:7] in BOARD_FILLS and (x1 - x0) > 40: continue
        if fill and fill[:7] == '#8a8f98': continue          # 면 이름 글자
        if fill and fill[:7] == '#ffffff' and only == 'o': continue   # 옛 홈 자리 흰 덮개(새 크기에선 홈 위치가 달라짐)
        if strk and strk[:7] == '#8a8f98': strk = None        # 문패 자리 점선(새로 그림)
        if not fill and not strk: continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if cy < oOY1 + 20: sec, wx, wy = 'o', oOX - cx, oOY1 - cy
        elif cy < oOY2 + oD + 20: sec, wx, wy = 'i', cx - oOX, oOY2 - cy
        else: continue
        if only and sec != only: continue
        key = None
        if sec == 'i' and MAT_OLD[0] <= wx <= MAT_OLD[2] and MAT_OLD[1] <= wy <= MAT_OLD[3]: key = 'mat'
        else:
            for name, (r, _) in OLDF.items():
                if r[0] <= wx <= r[2] and r[1] <= wy <= r[3]: key = name; break
        if key is None: continue
        d = Path(e).d()
        if not d: continue
        attrs = f'fill="{fill[:7] if fill else "none"}"'
        if fill and len(fill) == 9 and fill[7:] != 'ff': attrs += f' fill-opacity="{int(fill[7:], 16)/255:.3f}"'
        if 'evenodd' in str(e.values.get('fill-rule', '')): attrs += ' fill-rule="evenodd"'
        if strk: attrs += f' stroke="{strk[:7]}" stroke-width="{float(e.stroke_width or 1):.3f}" stroke-linejoin="round"'
        groups.setdefault((sec, key), []).append(f'<path d="{d}" {attrs}/>')
    return groups

def xf(old_rect, new_rect, mode, anchor, outside, oOY, nOX, nOY):
    """원본 시트(pt) → 새 시트(mm) 변환 matrix(a,0,0,a,e,f)"""
    ox0, oy0, ox1, oy1 = old_rect; nx0, ny0, nx1, ny1 = new_rect
    s = 1.0 if mode == 'crop' else min((nx1 - nx0) / (ox1 - ox0), (ny1 - ny0) / (oy1 - oy0))
    ocx, ncx = (ox0 + ox1) / 2, (nx0 + nx1) / 2
    oay, nay = ((oy0, ny0) if anchor == 'b' else ((oy0 + oy1) / 2, (ny0 + ny1) / 2))
    # world: x' = ncx + s (x - ocx), y' = nay + s (y - oay)
    if outside:   # 시트 X = OX - x
        e = nOX - ncx - s * (oOX - ocx)
    else:         # 시트 X = OX + x
        e = nOX + ncx - s * (oOX + ocx)
    f_ = nOY - nay - s * (oOY - oay)
    k = s / PT
    return f'matrix({k:.6f},0,0,{k:.6f},{e:.4f},{f_:.4f})', s

CUT, FOLD, INK, MUTE = '#EC008C', '#00A0E9', '#2B2E33', '#8A8F98'
FONT = 'Pretendard, Apple SD Gothic Neo, sans-serif'
def label(x, y, t, size=6, c=MUTE, w=600, anchor='middle'):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{anchor}">{t}</text>'

def section(OX, OY, outside, title, sub, out, clipdefs):
    m = -1 if outside else 1
    X = lambda x: OX + m * x
    Y = lambda y: OY - y
    pth = lambda pts: 'M' + ' L'.join(f'{X(x):.2f} {Y(y):.2f}' for x, y in pts) + 'Z'
    if not ART_ONLY:
        out.append(label(30, OY - H - S - FIN - 26, title, 9, INK, 700, 'start'))
        out.append(label(30, OY - H - S - FIN - 16, sub, 5.5, MUTE, 500, 'start'))
    out.append(f'<path d="{pth(outline_pts())}" fill="{"#FBFBFC" if outside else "#F7F8FA"}"/>')
    # 그림
    oOY = oOY1 if outside else oOY2
    items = MODE_OUT if outside else MODE_IN
    for name, (mode, anc) in items.items():
        (nr, npoly), (orr, _) = NEWF[name], OLDF[name]
        tr, s = xf(orr, nr, mode, anc, outside, oOY, OX, OY)
        cid = f'c{"o" if outside else "i"}{name}'
        poly = npoly or [(nr[0], nr[1]), (nr[2], nr[1]), (nr[2], nr[3]), (nr[0], nr[3])]
        clipdefs.append(f'<clipPath id="{cid}"><path d="{pth(poly)}"/></clipPath>')
        out.append(f'<g clip-path="url(#{cid})"><g transform="{tr}">{"".join(ART.get(("o" if outside else "i", name), []))}</g></g>')
    if not outside:   # 바닥 매트 (체크, 칸 크기 그대로)
        tr, _ = xf(MAT_OLD, MAT_NEW, 'crop', 'c', False, oOY, OX, OY)
        x0, y0, x1, y1 = MAT_NEW
        clipdefs.append(f'<clipPath id="cimat"><path d="{pth([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])}"/></clipPath>')
        out.append(f'<g clip-path="url(#cimat)"><g transform="{tr}">{"".join(ART.get(("i", "mat"), []))}</g></g>')
        if not ART_ONLY: out.append(label(X(0) + (-1 if outside else 1) * 0, Y(-D) + 22, f'바닥 매트 {x1-x0:.0f} × {y1-y0:.0f} (따로 재단)', 5.5, MUTE, 500))
    if ART_ONLY: return                       # 3D 텍스처용: 그림만
    # 칼선 · 접는 선
    out.append(f'<path d="{pth(outline_pts())}" fill="none" stroke="{CUT}" stroke-width="0.5" stroke-linejoin="round"/>')
    for x1, y1, x2, y2, _ in slots():
        out.append(f'<path d="{pth([(x1, y1), (x2, y1), (x2, y2), (x1, y2)])}" fill="#FFFFFF" stroke="{CUT}" stroke-width="0.4"/>')
    def slotpath(cx, cy, w, h):
        r = h / 2; a, b = X(cx - w / 2 + r), X(cx + w / 2 - r)
        return (f'M{min(a,b):.2f} {Y(cy) - r:.2f} H{max(a,b):.2f} A{r} {r} 0 0 1 {max(a,b):.2f} {Y(cy) + r:.2f} H{min(a,b):.2f} A{r} {r} 0 0 1 {min(a,b):.2f} {Y(cy) - r:.2f}Z')
    for c in (-HW - D / 2, HW + D / 2):
        out.append(f'<path d="{slotpath(c, H + S + 37, 100, 24)}" fill="#FFFFFF" stroke="{CUT}" stroke-width="0.5"/>')
    ws = min(HW / oHW, 1.0)                        # 왼문 그림과 같은 배율로 창도 줄임
    cx, r, yb, wh = -HW - D - HW / 2, 28 * ws, 95 * ws, 72 * ws   # 왼문 아치 창 (오른쪽 세로변은 덧창 경첩)
    a0, a1 = X(cx - r), X(cx + r); top = Y(yb + wh - r)
    sweep = 1 if outside else 0
    out.append(f'<path d="M{a1:.2f} {Y(yb):.2f} L{a0:.2f} {Y(yb):.2f} L{a0:.2f} {top:.2f} A{r} {r} 0 0 {1 - sweep if outside else 1} {a1:.2f} {top:.2f}" fill="none" stroke="{CUT}" stroke-width="0.5"/>')
    folds = [(-HW, 0, HW, 0), (-HW, 0, -HW, H), (HW, 0, HW, H), (-HW - D, H, -HW, H), (HW, H, HW + D, H), (-HW - D, H + S, -HW, H + S), (HW, H + S, HW + D, H + S),
             (-HW - D, 0, -HW - D, H), (HW + D, 0, HW + D, H), (cx + r, yb, cx + r, yb + wh - r)] + [(a[0], a[1], b[0], b[1]) for a, b in GLUE_FOLDS]
    for x1, y1, x2, y2 in folds:
        out.append(f'<line x1="{X(x1):.2f}" y1="{Y(y1):.2f}" x2="{X(x2):.2f}" y2="{Y(y2):.2f}" stroke="{FOLD}" stroke-width="0.35" stroke-dasharray="4 2"/>')
    if outside:
        x1, y1, x2, y2 = SIGN_AREA; a, b = sorted((X(x1), X(x2)))
        out.append(f'<rect x="{a:.2f}" y="{Y(y2):.2f}" width="{b-a:.2f}" height="{y2-y1:.2f}" fill="none" stroke="{MUTE}" stroke-width="0.4" stroke-dasharray="1.5 1.5"/>')
    for x, y, t in [(0, -D - 5, f'{W:.0f}'), (-HW - D / 2, -5, f'{D:.0f}'), (-HW - D - HW / 2, -5, f'{HW:.0f}')]:
        out.append(label(X(x), Y(y) + 4, t + ' mm', 5.5, MUTE, 500))

def build(out_path):
    global ART
    ART = art_by_face()
    pad = 35
    OX = DX + pad
    OY1 = 30 + 48 + 10 + H + S + FIN
    OY2 = OY1 + D + 26 + 10 + H + S + FIN
    Wd, Hd = 2 * OX, OY2 + D + 40
    body, clips = [], []
    body.append(label(30, 22, f'RUMO 하우스 박스 전개도 — 새 크기 {W:.0f} × {D:.0f} × {H:.0f} (지붕 꼭대기 {TOP:.0f}) mm', 11, INK, 700, 'start'))
    body.append(label(30, 34, f'판지 3T · 펼친 크기 {2*DX:.0f} × {H+S+FIN+D:.0f} mm · 지붕 경사 30° 그대로 · 그림은 270 기준 원본을 면마다 비율 유지해 줄임(지붕 체크는 처마 쪽부터, 매트는 가운데 기준으로 칸 크기 그대로 잘라 냄) · 분홍 = 칼선, 하늘 점선 = 접는 선', 6, MUTE, 500, 'start'))
    section(OX, OY1, True, '① 바깥면 (인쇄면 — 뒤집힌 모습)', '오른문에 로고 · 왼문에 아치 창 · 지붕 체크', body, clips)
    section(OX, OY2, False, '② 안쪽면', '오른문 안쪽 로고 · 바닥 매트', body, clips)
    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{Wd:.1f}mm" height="{Hd:.1f}mm" viewBox="0 0 {Wd:.2f} {Hd:.2f}">\n'
           f'<defs>{"".join(clips)}</defs>\n<rect width="{Wd:.2f}" height="{Hd:.2f}" fill="#FFFFFF"/>\n' + '\n'.join(body) + '\n</svg>\n')
    open(out_path, 'w', encoding='utf-8').write(svg)
    return OX, OY1, OY2, Wd, Hd

if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'art', 'rumo-print-dieline-180.svg')
    print(build(o), f'H={H} R={R} S={S:.2f}')
