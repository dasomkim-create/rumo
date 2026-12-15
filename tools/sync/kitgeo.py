"""RUMO v8 조립 키트 — 부품 형상(탭·홈 포함)·런너 배치·게이트·조립 점검의 단일 원본.
박스: 바닥 200 × 깊이 220 × 벽 178 (지붕 꼭대기 236, 경사 30°) — 12/2 실물 크기 조정.
좌표: mm, y 위쪽. 박스 x는 가운데 0 (안쪽 -97..97), z는 뒷벽 바깥 0 → 문 220.
런너 좌표는 x -96..96, y 0..212 (안쪽 구멍 -93.5..93.5 × 2.5..209.5)."""
import math
from shapely.geometry import Polygon, box as sbox
from shapely import affinity

KT, T = 1, 3                            # 키트 폼보드 1T (12/8) · 박스 판지 3T
SLOT = KT + 0.2                         # 끼우는 홈 폭 = 판 두께 + 여유 0.2
BW, BD, BTOP = 200, 220, 236
HW = BW / 2
BR = round(HW * 78 / 135, 2)            # 지붕 높이 57.78 (경사 30° 그대로)
BH = BTOP - BR                          # 벽 178.22
TAN = BR / HW
IX = HW - T                             # 안쪽 벽면 x = ±97
def roof_in(x): return BH + (HW - abs(x)) * TAN     # 지붕 안쪽 면 높이
RUN_W, RUN_H, IN = 192, 212, (-93.5, 2.5, 93.5, 209.5)

# 안쪽 배치 (박스 x): 아치 패널 | 칸막이 | 선반칸 40 (오른쪽)
A1_X0, A1_W = -IX, 140                  # 아치 패널 x -97..43
ARCH_R, ARCH_SPRING = 63, 127           # 입구 폭 126, 꼭대기 190
A1_CAP = 198
DIV_X = A1_X0 + A1_W                    # 칸막이 43..48
DIV_H = 175
SHELF_X0 = 52.5                         # 선반 52.5..92.5 (오른쪽 칸 40 그대로)
ARCH_CX = A1_X0 + A1_W / 2              # 아치 가운데 x -27 (루모 자리)
A1_Z = 203                              # 아치 패널 앞면 z
CHIM_X, CHIM_Z = 52, 150                # 굴뚝 (오른쪽 지붕)
PLW, PLD = 104, 152                     # 받침 블록 (입구 126 · 배송 때 뒤로 접힌 트레이 날개 ±54 사이)

def arc(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
def rect(x1, y1, x2, y2): return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
def wave(amp, L=95, w=4):
    pts = [(amp * math.sin((L * i / 40) / L * math.pi * 2.2), L * i / 40) for i in range(41)]
    return [(px - w, py) for px, py in pts] + [(px + w, py) for px, py in reversed(pts)]

# ───── 부품 (로컬 좌표 · outline, holes)
def a1_top(u):                          # 지붕 아래 2mm 여유, 위로는 CAP
    return min(A1_CAP, roof_in(A1_X0 + u) - T - 2)
def A1():
    W, r, sp = A1_W, ARCH_R, ARCH_SPRING; c = W / 2; p0, p1 = c - r, c + r
    tab = lambda u0: [(u0, 0), (u0, -5), (u0 + 5, -5), (u0 + 5, 0)]
    top_knee = HW - abs(A1_X0) + 0.0
    uk = (A1_CAP + T + 2 - BH) / TAN    # 꺾이는 점: 지붕이 CAP 높이가 되는 |x|
    uk = A1_X0 + (HW - uk) if A1_X0 < 0 else 0
    u_knee = abs(-HW + (HW - (A1_CAP + T + 2 - BH) / TAN)) - abs(A1_X0)
    u_knee = (HW - (A1_CAP + T + 2 - BH) / TAN) * -1 - A1_X0   # x_knee - x0
    x_knee = -(HW - (A1_CAP + T + 2 - BH) / TAN)
    u_knee = x_knee - A1_X0
    o = [(0, 0)] + tab(1) + [(p0, 0), (p0, sp)] + arc(c, sp, r, math.pi, 0)[1:-1] + [(p1, sp), (p1, 0)] + tab(W - 6) + [(W, 0), (W, a1_top(0)), (W - u_knee, A1_CAP), (u_knee, A1_CAP), (0, a1_top(0))]   # 위 모서리 양쪽 같은 각 (12/15)
    return o, []
def C1():   # u = 깊이(박스 z-3), v = 높이(박스 y-T)
    o = [(0, 0), (27, 0), (27, -5), (47, -5), (47, 0), (147, 0), (147, -5), (167, -5), (167, 0), (197, 0), (197, DIV_H), (0, DIV_H)]
    holes = [rect(u - 7.5, v - SLOT / 2, u + 7.5, v + SLOT / 2) for u in (47, 147) for v in (67, 134)]
    return o, holes
def SHELF():  # x: 칸막이 쪽 -10 ~ 벽 쪽 51, y = 깊이
    o = [(0, 0), (40, 0), (40, 39.5), (51, 39.5), (51, 54.5), (40, 54.5), (40, 139.5), (51, 139.5), (51, 154.5), (40, 154.5), (40, 197), (0, 197),
         (0, 154.5), (-10, 154.5), (-10, 139.5), (0, 139.5), (0, 54.5), (-10, 54.5), (-10, 39.5), (0, 39.5)]
    return o, []
def SIGN(): return rect(0, 0, 90, 40), []
def WALL(h):     # 굴뚝 앞·뒤 벽 (30 폭), 아래 탭 16×5
    return [(0, 0), (7, 0), (7, -5), (23, -5), (23, 0), (30, 0), (30, h), (0, h)], []
def SIDEWALL():  # 굴뚝 옆벽 (20 폭) — 아래가 지붕 경사(30°)를 따라 잘림
    rise = 20 * TAN
    return [(0, 0), (6, 6 * TAN), (6 + 2.5, 6 * TAN - 4.3), (14 + 2.5, 14 * TAN - 4.3), (14, 14 * TAN), (20, rise), (20, 60), (0, 60)], []
def CAP(): return rect(0, 0, 40, 40), [rect(cx - 4, cy - SLOT / 2, cx + 4, cy + SLOT / 2) for cx, cy in ((10, 28), (30, 28), (20, 12))]
def RIBBON(amp, top):
    """물결 리본 + 꼭지 장식을 한 조각으로 (리본 끝 5mm가 캡 홈에 들어감)."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    body = Polygon(wave(amp)); ex = amp * math.sin(math.pi * 2.2)
    if top == 'clover': t = unary_union([Point(ex + a * 7.2, 103 + b * 7.2).buffer(8, 16) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))])
    elif top == 'dot': t = Point(ex, 103).buffer(11, 24).difference(Point(ex, 104).buffer(5, 16))
    else: t = Polygon([(ex - 10, 95), (ex + 10, 95), (ex + 10, 103)] + arc(ex, 103, 10, 0, math.pi)[1:-1] + [(ex - 10, 103)])
    u = unary_union([body, t]).buffer(0)
    return list(u.exterior.coords)[:-1], [list(r.coords)[:-1] for r in u.interiors]
BRK = 37    # 고정 고리 몸통 = 오른 날개 끝 ↔ 대문 뒤 거리
def BRACKET(): b = BRK + 5; return [(0, 3), (5, 3), (5, 0), (b, 0), (b, 3), (b + 5, 3), (b + 5, 12), (b, 12), (b, 15), (5, 15), (5, 12), (0, 12)], []
def RIB():   # 리모컨 지지 리브: u = 대문에서 앞으로, v = 바닥판 위로
    return [(22, 0), (30, 0), (30, -5), (40, -5), (40, 0), (66, 0), (66, -5), (76, -5), (76, 0), (86, 0), (86, 20), (81, 20), (80, 13.5), (59, 6), (41.9, 53), (35, 53)], []

def place(geom, dx, dy, rot=0):
    o, holes = geom
    def tr(p):
        x, y = p
        if rot == 90: x, y = -y, x
        return (x + dx, y + dy)
    return [tr(p) for p in o], [[tr(p) for p in h] for h in holes]

# ───── 런너 배치 (code, 이름, 형상, dx, dy, rot)
RUNNERS = {
    'A': [('A1', '아치 패널', A1(), -70, 9.5, 0), ('D8', '굴뚝 캡', CAP(), -20, 10, 0)],   # 캡은 아치 입구 안
    'B': [('F1', '리모컨 리브', RIB(), -110, 11, 0), ('F2', '리모컨 리브', RIB(), -21, 11, 0),
          ('B1', '물결 리본 · 네잎', RIBBON(9, 'clover'), -91, 107, -90), ('B2', '물결 리본 · 동그라미', RIBBON(7, 'dot'), -91, 146, -90),
          ('C2', '물결 리본 · 아치', RIBBON(8, 'arch'), -91, 186, -90),
          ('E1', '고정 고리', BRACKET(), 42, 160, 0), ('E2', '고정 고리', BRACKET(), 42, 185, 0), ('D3', '문패', SIGN(), 88, 67, 90)],
    'C': [('C1', '칸막이', C1(), 86, 6, 90)],
    'D': [('D1', '선반', SHELF(), -81, 6, 0), ('D2', '선반', SHELF(), -18, 6, 0),
          ('D4', '굴뚝 벽 (위)', WALL(45.3), 61, 10, 0), ('D5', '굴뚝 벽 (아래)', WALL(62.7), 61, 63, 0), ('D6', '굴뚝 옆벽', SIDEWALL(), 37, 6, 0),
          ('D7', '굴뚝 옆벽', SIDEWALL(), 37, 146.5, 0)],
}
def placed(r):
    out = []
    for code, name, g, dx, dy, rot in RUNNERS[r]:
        if rot == -90:   # 리본: 세로 → 가로 (x = dx + py, y = dy - px)
            o, h = g; out.append((code, name, [(dx + py, dy - px) for px, py in o], [[(dx + py, dy - px) for px, py in r] for r in h])); continue
        o, h = place(g, dx, dy, rot); out.append((code, name, o, h))
    return out
def poly(o, h=()): return Polygon(o, [list(x) for x in h]).buffer(0)

def gates(r):
    """각 부품에서 가장 가까운 틀 안쪽 변으로 4mm 게이트(연결 다리)."""
    x1, y1, x2, y2 = IN; out = []
    for code, name, o, h in placed(r):
        P = poly(o, h); bx1, by1, bx2, by2 = P.bounds; cx, cy = (bx1 + bx2) / 2, (by1 + by2) / 2
        cands = [(by1 - y1, (cx - 2, y1, cx + 2, by1)), (y2 - by2, (cx - 2, by2, cx + 2, y2)), (bx1 - x1, (x1, cy - 2, bx1, cy + 2)), (x2 - bx2, (bx2, cy - 2, x2, cy + 2))]
        others = [poly(o2, h2) for c2, _, o2, h2 in placed(r) if c2 != code]
        for d, g in sorted(cands):
            G = sbox(*g).buffer(-0.01)
            if sbox(*g).buffer(0.05).intersects(P) and not any(G.intersects(Q) for Q in others): out.append((code, g)); break
        else: out.append((code, sorted(cands)[0][1]))
    return out

# ───── 조립 점검
def check():
    rep = []
    def ok(c, msg): rep.append(('OK ' if c else '!! ') + msg); return c
    inner = sbox(*IN)
    for r in 'ABCD':
        ps = placed(r)
        for code, name, o, h in ps:
            P = poly(o, h)
            ok(inner.buffer(-2).contains(P), f'런너 {r} · {code} {name}: 틀 안쪽 2mm 안에 들어감 (bounds {tuple(round(v,1) for v in P.bounds)})')
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                d = poly(ps[i][2], ps[i][3]).distance(poly(ps[j][2], ps[j][3]))
                ok(d >= 2, f'런너 {r} · {ps[i][0]}↔{ps[j][0]} 간격 {d:.1f}mm (≥2)')
    ok(RUN_W <= 2 * IX and RUN_H <= BD - 2 * T, f'런너 {RUN_W}×{RUN_H} ≤ 바닥 안쪽 {2*IX:.0f}×{BD-2*T}')
    ok(5 >= T, 'A1·C1 바닥 탭 5mm ≥ 바닥 판지 3T')
    ok(10 >= (SHELF_X0 - DIV_X - KT) + KT, f'선반 안쪽 탭 10mm ≥ 칸막이까지 틈 {SHELF_X0-DIV_X-KT} + 칸막이 {KT}T')
    ok(11 >= (IX - (SHELF_X0 + 40)) + T, f'선반 바깥 탭 11mm ≥ 벽까지 틈 {IX-(SHELF_X0+40):.1f} + 벽 3T')
    ok(5 >= T, '굴뚝 벽 탭 5mm ≥ 지붕 판지 3T')
    ok(abs(BRK - (TRAY_WR * math.sin(0.6) + 1)) < 0.5, f'고정 고리 몸통 {BRK}mm = 오른 날개 끝 ↔ 대문 뒤 {TRAY_WR*math.sin(0.6)+1:.1f}mm')
    # 공간
    a1 = poly(*A1())
    ok(all(a1_top(u) <= roof_in(A1_X0 + u) - T - 1.9 for u in (0, 20, 40, 70, 100, 140)), f'A1 윗변이 지붕 안쪽 아래 (왼쪽 끝 {a1_top(0):.1f} < 지붕 {roof_in(A1_X0)-T:.1f})')
    top = ARCH_SPRING + ARCH_R
    ok(top - (4 + ROBOT['H']) >= 5, f'아치 꼭대기 {top} − (받침 4 + 루모 180) = 여유 {top-184}mm')
    ok(PLW <= 2 * ARCH_R, f'받침 블록 폭 {PLW} ≤ 아치 입구 {2*ARCH_R}')
    ok(ROBOT['W'] <= 2 * ARCH_R - 10, f"루모 폭 {ROBOT['W']} < 입구 {2*ARCH_R} (양쪽 {(2*ARCH_R-ROBOT['W'])/2:.1f})")
    ok(ARCH_CX + PLW / 2 < DIV_X, f'받침 블록 오른쪽 끝 {ARCH_CX+PLW/2} < 칸막이 {DIV_X}')
    ok(T + DIV_H < roof_in(DIV_X + KT) - 2, f'칸막이 {DIV_H} + 바닥 < 지붕 안쪽 {roof_in(DIV_X+KT):.1f} (x {DIV_X+KT})')
    ok(T + 134 + KT < roof_in(SHELF_X0 + 40) - 20, f'위 선반 {T+134+KT} — 지붕 {roof_in(SHELF_X0+40):.1f}까지 물건 칸 {roof_in(SHELF_X0+40)-T-134-KT:.0f}mm')
    ok(CHIM_X - 20 > 0 and CHIM_X + 20 < HW - 8, f'굴뚝 {CHIM_X-20}..{CHIM_X+20} 이 오른쪽 지붕 안 (0..{HW})')
    # 배송 상태 높이 (런너 4장 위)
    yr = T + 4 * KT
    head = lambda dx: 4 + 134 + 44 * math.sqrt(max(0, 1 - (dx / 50) ** 2))
    gap = min(roof_in(dx) - (yr + head(dx)) for dx in [i * 2.5 for i in range(21)])
    ok(gap > 3, f'배송: 런너 4장({yr}) 위 루모 머리 ↔ 지붕 최소 {gap:.1f}mm')
    for nm, x, h in [('트레이 꼭대기', 0, TRAY_PEAK), ('트레이 어깨', TRAY_CW, TRAY_SIDE), ('왼 날개(뒤로 접힘)', TRAY_CW + KT + 1, TRAY_WL_TOP), ('오른 날개(뒤로 접힘)', TRAY_CW + KT + 1, TRAY_WR_TOP)]:
        ok(roof_in(x) - (yr + h) >= 2, f'배송: {nm} {yr + h:.1f} < 지붕 {roof_in(x):.1f} (x {x})')
    ok(PLW / 2 + 1 <= TRAY_CW, f'배송: 받침 블록 반폭 {PLW/2} < 접힌 트레이 날개 안쪽 {TRAY_CW} (받침 블록이 날개 사이로 들어감)')
    ok(PLW / 2 - (32 + 16) >= 3, f'받침 블록 발 홈 바깥 테두리 {PLW/2-48}mm (≥3)')
    ok(TRAY_CW + KT + 1 + 2 <= IX and 2 * TRAY_CW + 2 * KT <= 2 * IX, f'배송: 트레이 날개 뒤로 접으면 폭 {2*TRAY_CW+2*KT+2} ≤ 안쪽 {2*IX:.0f}')
    # 리모컨 거치
    beta = 20; com_z = 59 - 55 * math.sin(math.radians(beta)) + 11 * math.cos(math.radians(beta))
    ok(com_z < 59, f'리모컨 무게중심 z {com_z:.1f} < 바닥 닿는 점 z 59 → 리브 쪽으로 기대어 안정')
    return rep

# ───── 굿즈 · 트레이 포켓 (실측값이 오면 여기 숫자만 바꾸면 트레이·도면·점검이 같이 바뀌어요)
ROBOT = dict(W=105, L=165, H=180)        # 상품 표기 치수 (폭 × 길이 × 높이)
ROBOT_MODEL = dict(head_w=100, head_front=82, nose=87, paw=(30, 40), paw_x=32, paw_z=(58, -55))  # 3D 모형 가정값 — 실측 필요
REMOTE = dict(W=50, L=110, T=22)         # 가정값 — 실측 필요
COASTER = dict(r=9.5, T=4)               # 네잎 = 지름 19 원 4개 → 36.1 × 36.1, 코르크 4T
BONE = dict(L=60, W=22, T=5, hole=3)     # 뼈 네임태그 폼보드 5T, 끈 구멍 Ø3
PRESS = 0.2      # 코스터·네임태그 포켓은 0.2mm 작게 → 폼이 눌리며 잡아 줌 (세워도 안 빠짐)
SLIP = 0.5       # 리모컨(딱딱한 플라스틱)은 0.5mm 크게 → 밴드로 잡음
BACK_T = 1       # 날개 뒷판: 그레이보드 1T
TRAY_Z, DOOR_Z, DOCK_Z = 168, 217, 80   # 배송 때 트레이 앞면 · 닫힌 문 안쪽 · 받침 블록 중심 (박스 z)
# 동네 트레이 (새 박스: 배송 때 지붕 아래로 들어가게 대문 82% · 오른 날개는 리모컨 실물 폭 때문에 64)
TRAY_CW = 54                     # 대문 반폭 (폭 108)
TRAY_SIDE, TRAY_PEAK = 161, 194  # 대문 어깨 · 박공 꼭대기
TRAY_WIN = (37.5, 10, 170)       # 루모 창: 반폭 · 아래 · 꼭대기 (폭 75 < 머리 100)
TRAY_WL, TRAY_WR = 54, 64        # 왼 날개(계단 박공) · 오른 날개(종 지붕) 폭
TRAY_WL_TOP, TRAY_WR_TOP = 175, 175
TRAY_BASE = 90                   # 바닥판 깊이
COASTER_AT = [(-77.8, 136), (-77.8, 94)]; BONE_AT = (-83, 41); REMOTE_AT = (TRAY_CW + TRAY_WR / 2, 88)

def P_(o, h=()): return Polygon(o, [list(x) for x in h]).buffer(0)
def clover_poly(cx, cy, r=None):
    r = r or COASTER['r']; from shapely.geometry import Point
    from shapely.ops import unary_union
    return unary_union([Point(cx + a * r * .9, cy + b * r * .9).buffer(r, 64) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))])
def bone_poly(cx, cy, vertical=True):
    from shapely.geometry import Point
    from shapely.ops import unary_union
    hl, hw = BONE['L'] / 2 - 6, BONE['W'] / 2 - 6     # 끝 원 r6
    g = unary_union([sbox(-hl + 4, -5, hl - 4, 5)] + [Point(x, y).buffer(6, 48) for x in (-hl, hl) for y in (-hw, hw)])
    g = affinity.rotate(g, 90, origin=(0, 0)) if vertical else g
    return affinity.translate(g, cx, cy)
def bone_hole(cx, cy, vertical=True):
    from shapely.geometry import Point
    hx = BONE['L'] / 2 - 14
    return Point(cx, cy + hx).buffer(BONE['hole'] / 2, 24) if vertical else Point(cx + hx, cy).buffer(BONE['hole'] / 2, 24)
def rrect_poly(x1, y1, x2, y2, r): return sbox(x1 + r, y1 + r, x2 - r, y2 - r).buffer(r, 32)
def remote_window():
    cx, cy = REMOTE_AT; w, l = REMOTE['W'] / 2 + SLIP, REMOTE['L'] / 2 + SLIP
    return rrect_poly(cx - w, cy - l, cx + w, cy + l, 4)
def band_slits():                       # 밴드 슬릿 12 × 2, 창에서 6.5mm 떨어짐
    cx, cy = REMOTE_AT; e = REMOTE['L'] / 2 + SLIP + 6.5
    return [sbox(cx - 6, cy - e - 2, cx + 6, cy - e), sbox(cx - 6, cy + e, cx + 6, cy + e + 2)]
def deco_squares():
    c = TRAY_CW + TRAY_WR / 2
    return [rrect_poly(c - 18, 157, c - 8, 166, 2), rrect_poly(c + 8, 157, c + 18, 166, 2)]
def finger(cx, cy, r=6):
    from shapely.geometry import Point
    return Point(cx, cy).buffer(r, 32)
def pockets():
    """(이름, 물건 모양, 칼선 구멍 모양, 손가락 홈) — 트레이 좌표"""
    out = []
    for k, (x, y) in enumerate(COASTER_AT):
        item = clover_poly(x, y); out.append((f'코스터 {k+1}', item, item.buffer(-PRESS, join_style=1), finger(x - 18.5, y)))
    item = bone_poly(*BONE_AT); out.append(('네임태그', item, item.buffer(-PRESS, join_style=1), finger(BONE_AT[0] + 8.5, BONE_AT[1])))
    out.append(('리모컨', sbox(REMOTE_AT[0] - REMOTE['W'] / 2, REMOTE_AT[1] - REMOTE['L'] / 2, REMOTE_AT[0] + REMOTE['W'] / 2, REMOTE_AT[1] + REMOTE['L'] / 2), remote_window(), None))
    return out
def tray_holes():
    """트레이 날개에 뚫는 칼선 (포켓 + 손가락 홈 합침) + 밴드 슬릿 + 장식 창"""
    hs = []
    for _, _, cutp, notch in pockets(): hs.append(cutp.union(notch) if notch is not None else cutp)
    return hs + band_slits() + deco_squares()
def wing_L():
    a, b = -TRAY_CW, -TRAY_CW - TRAY_WL; e = TRAY_WL_TOP - 15     # 가장자리 160, 5mm씩 세 계단 → 175
    st = [(a, e), (a - 7, e), (a - 7, e + 5), (a - 15, e + 5), (a - 15, e + 10), (a - 22, e + 10), (a - 22, e + 15),
          (b + 22, e + 15), (b + 22, e + 10), (b + 15, e + 10), (b + 15, e + 5), (b + 7, e + 5), (b + 7, e), (b, e)]
    return P_([(b, 0), (a, 0)] + st)
def wing_R():
    a, b = TRAY_CW, TRAY_CW + TRAY_WR; c, hw = (a + b) / 2, TRAY_WR / 2; sh = 152; bb = TRAY_WR_TOP - sh
    q = [(a, 0), (b, 0), (b, sh)] + [(c + hw * math.cos(t), sh + bb * math.sin(t)) for t in [math.pi * k / 32 for k in range(1, 32)]] + [(a, sh)]
    return P_(q)
def center_panel():
    return P_([(-TRAY_CW, 0), (TRAY_CW, 0), (TRAY_CW, TRAY_SIDE), (0, TRAY_PEAK), (-TRAY_CW, TRAY_SIDE)])
def tray_window():
    hw, yb, yt = TRAY_WIN; sp = yt - hw
    return Polygon([(-hw, yb), (hw, yb), (hw, sp)] + arc(0, sp, hw, 0, math.pi)[1:-1] + [(-hw, sp)])
def tray_circle():
    from shapely.geometry import Point
    return Point(0, (TRAY_WIN[2] + TRAY_PEAK) / 2 + 1, ).buffer(6.5, 32)
def backings():
    """날개 뒷판 (그레이보드 1T) — 접는 선에서 2mm 띄움, 바깥 1mm 안쪽. 밴드 슬릿·장식 창은 뒷판에도 뚫어요."""
    L = wing_L().buffer(-1, join_style=2).intersection(sbox(-300, -10, -TRAY_CW - 2, 300))
    R = wing_R().buffer(-1, join_style=2).intersection(sbox(TRAY_CW + 2, -10, 300, 300))
    for h in band_slits() + deco_squares(): R = R.difference(h)
    return L, R

def goods_check():
    rep = []
    def ok(c, msg): rep.append(('OK ' if c else '!! ') + msg); return c
    for name, item, cutp, notch in pockets():
        wing = wing_L() if item.centroid.x < 0 else wing_R()
        hole = cutp.union(notch) if notch is not None else cutp
        others = [h for h in tray_holes() if not h.equals(hole)]
        m_edge = wing.exterior.distance(hole); m_other = min(hole.distance(h) for h in others)
        bx = item.bounds
        ok(m_edge >= 5, f'{name}: 날개 가장자리까지 폼 {m_edge:.1f}mm (≥5)')
        ok(m_other >= 5, f'{name}: 옆 구멍까지 폼 {m_other:.1f}mm (≥5)')
        fit = (cutp.bounds[2] - cutp.bounds[0]) - (bx[2] - bx[0])
        ok(True, f'{name}: 물건 {bx[2]-bx[0]:.1f} × {bx[3]-bx[1]:.1f} · 구멍 {cutp.bounds[2]-cutp.bounds[0]:.1f} × {cutp.bounds[3]-cutp.bounds[1]:.1f} ({fit:+.1f})')
    for nm, t in (('코스터', COASTER['T']), ('네임태그', BONE['T'])):   # 1T 날개 + 뒷판 → 포켓 깊이 1, 굿즈는 바깥으로 튀어나옴
        stick = t - KT; gap = IX - (TRAY_CW + KT + 1 + stick)
        ok(gap >= 3, f'{nm} {t}T: 포켓 깊이 {KT}라 {stick}mm 튀어나옴 → 배송 때 접힌 날개 바깥 ↔ 옆벽 여유 {gap:.0f}mm')
    out = REMOTE['T'] - KT
    ok(TRAY_Z + out < DOOR_Z, f"리모컨은 뒷판에 닿고 앞으로 {out}mm 나옴 → {TRAY_Z+out} < 문 안쪽 {DOOR_Z} (여유 {DOOR_Z-TRAY_Z-out}mm), 밴드가 앞에서 잡음")
    hf = DOCK_Z + ROBOT_MODEL['head_front']; tb = TRAY_Z - KT
    ok(hf < tb, f"루모 얼굴 앞 z {hf} < 트레이 뒷면 {tb} (여유 {tb-hf}mm) · 머리 폭 {ROBOT_MODEL['head_w']} > 대문 창 {2*TRAY_WIN[0]:.0f} → 앞으로 안 빠짐")
    ok(min(s.distance(remote_window()) for s in band_slits()) >= 5, '밴드 슬릿 ↔ 리모컨 창 폼 6.5mm (≥5)')
    return rep

if __name__ == '__main__':
    for line in check() + goods_check(): print(line)
