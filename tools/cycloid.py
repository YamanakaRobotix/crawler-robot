#!/usr/bin/env python3
"""サイクロイド減速機の曲線板（ディスク）の形を作る → DXF と SVG

  python3 tools/cycloid.py --pins 24 --pin-circle 90 --pin-dia 5 --ecc 1.2 --out out/disc23
  python3 tools/cycloid.py --pins 36 --pin-circle 120 --pin-dia 4 --ecc 1.0 --out out/disc35

  --pins        外のピンの数 N（減速比は N − 1。24 → 23:1、36 → 35:1）
  --pin-circle  外のピンを並べる円の直径 [mm]
  --pin-dia     外のピン（ローラー）の直径 [mm]
  --ecc         偏心量 e [mm]（入力の軸と曲線板の中心のずれ）
  --clearance   かみ合いのすき間 [mm]（形を内側へ細らせる。3D プリントは 0.1〜0.2、切削は 0.02〜0.05）
  --out-pins / --out-circle / --out-pin-dia   出力のピンの数・並べる円の直径・ピンの直径（曲線板の穴は ピンの直径 ＋ 2e）
  --bore        真ん中の穴（偏心軸のベアリングの外径）[mm]

寸法は mm。作る前に、条件（とがらない・ピンどうしが当たらない）を確かめて、だめなら止まる。
形の式：x = R cosθ − r cos(θ+ψ) − e cos(Nθ)、y = −R sinθ + r sin(θ+ψ) + e sin(Nθ)、
        ψ = atan2(sin((1−N)θ), R/(eN) − cos((1−N)θ))（R：ピンの円の半径、r：ピンの半径）
"""
import argparse
import math
import os


def profile(n, R, r, e, pts=3600):
    """曲線板の外形（1 周）"""
    out = []
    for i in range(pts):
        t = 2 * math.pi * i / pts
        psi = math.atan2(math.sin((1 - n) * t), R / (e * n) - math.cos((1 - n) * t))
        out.append((R * math.cos(t) - r * math.cos(t + psi) - e * math.cos(n * t),
                    -R * math.sin(t) + r * math.sin(t + psi) + e * math.sin(n * t)))
    return out


def check(n, R, r, e):
    """作れる形か。だめな理由の文を返す（よければ空）"""
    bad = []
    k = e * n / R
    if not 0 < k < 1:
        bad.append(f'偏心が大きすぎる：e × N ÷ R ＝ {k:.2f}（1 より小さく。0.5〜0.8 がよい）→ 山がとがる')
    if 2 * r >= 2 * R * math.sin(math.pi / n):
        bad.append(f'ピンどうしが当たる：ピンの直径 {2 * r:.2f} ≥ ピンの間隔 {2 * R * math.sin(math.pi / n):.2f}')
    if not bad:
        # ピンの半径ぶん内側へずらした形が折り返さないこと（折り返す＝ピンが形を削る：アンダーカット）。
        # もとの曲線（ピンの中心が通る道）と、ずらした形が、同じ向きに進んでいるかを数値で見る
        m = 7200
        base = [(R * math.cos(t) - e * math.cos(n * t), -R * math.sin(t) + e * math.sin(n * t)) for t in (2 * math.pi * i / m for i in range(m))]
        prof = profile(n, R, r, e, m)
        for i in range(m):
            bx, by = base[(i + 1) % m][0] - base[i - 1][0], base[(i + 1) % m][1] - base[i - 1][1]
            px, py = prof[(i + 1) % m][0] - prof[i - 1][0], prof[(i + 1) % m][1] - prof[i - 1][1]
            if bx * px + by * py <= 0:
                bad.append(f'ピンが太すぎる：ピンの半径 {r:.2f} mm が、形のいちばんきつい曲がりより大きい（ピンを細く・偏心を小さく・ピンの円を大きく）')
                break
    return bad


def mesh_gap(n, R, r, e, prof):
    """曲線板を偏心させて置いたとき、外のピンと形のすき間のいちばん小さい値（0 に近ければ、式どおりにかみ合っている）"""
    best = None
    for cx in (e, -e):
        g = min(math.hypot(x + cx - R * math.cos(2 * math.pi * k / n), y - R * math.sin(2 * math.pi * k / n)) - r
                for x, y in prof[::6] for k in range(n))
        best = (g, cx) if best is None or abs(g) < abs(best[0]) else best
    return best   # (すき間, 曲線板をずらした向き)


def circle(cx, cy, d, pts=90):
    return [(cx + d / 2 * math.cos(2 * math.pi * i / pts), cy + d / 2 * math.sin(2 * math.pi * i / pts)) for i in range(pts)]


def offset_in(prof, c):
    """形を内側へ c だけ細らせる（すき間）。法線は隣の点から"""
    if c <= 0:
        return prof
    out, m = [], len(prof)
    for i, (x, y) in enumerate(prof):
        (x0, y0), (x1, y1) = prof[i - 1], prof[(i + 1) % m]
        tx, ty = x1 - x0, y1 - y0
        L = math.hypot(tx, ty)
        nx, ny = ty / L, -tx / L
        if nx * x + ny * y < 0:      # 外向きにそろえる
            nx, ny = -nx, -ny
        out.append((x - nx * c, y - ny * c))
    return out


def dxf(path, loops, circles):
    s = ['0', 'SECTION', '2', 'ENTITIES']
    for lp in loops:
        s += ['0', 'LWPOLYLINE', '8', 'disc', '90', str(len(lp)), '70', '1']
        for x, y in lp:
            s += ['10', f'{x:.5f}', '20', f'{y:.5f}']
    for cx, cy, d in circles:
        s += ['0', 'CIRCLE', '8', 'holes', '10', f'{cx:.5f}', '20', f'{cy:.5f}', '40', f'{d / 2:.5f}']
    s += ['0', 'ENDSEC', '0', 'EOF']
    open(path, 'w').write('\n'.join(s) + '\n')


def svg(path, loops, circles, ring):
    ext = max(max(abs(v) for p in lp for v in p) for lp in loops + [circle(x, y, d) for x, y, d in ring]) + 3
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-ext:.2f} {-ext:.2f} {2 * ext:.2f} {2 * ext:.2f}" width="{2 * ext:.1f}mm" height="{2 * ext:.1f}mm">']
    for lp in loops:
        o.append('<path fill="none" stroke="#000" stroke-width="0.15" d="M' + ' L'.join(f'{x:.4f},{-y:.4f}' for x, y in lp) + ' Z"/>')
    for cx, cy, d in circles:
        o.append(f'<circle fill="none" stroke="#000" stroke-width="0.15" cx="{cx:.4f}" cy="{-cy:.4f}" r="{d / 2:.4f}"/>')
    for cx, cy, d in ring:   # 外のピン（参考。曲線板を e だけずらした位置）
        o.append(f'<circle fill="none" stroke="#c33" stroke-width="0.1" stroke-dasharray="0.6 0.4" cx="{cx:.4f}" cy="{-cy:.4f}" r="{d / 2:.4f}"/>')
    o.append('</svg>')
    open(path, 'w').write('\n'.join(o) + '\n')


def main():
    a = argparse.ArgumentParser(description='サイクロイド減速機の曲線板の形（DXF・SVG）')
    a.add_argument('--pins', type=int, required=True)
    a.add_argument('--pin-circle', type=float, required=True)
    a.add_argument('--pin-dia', type=float, required=True)
    a.add_argument('--ecc', type=float, required=True)
    a.add_argument('--clearance', type=float, default=0.0)
    a.add_argument('--out-pins', type=int, default=6)
    a.add_argument('--out-circle', type=float, default=0.0)
    a.add_argument('--out-pin-dia', type=float, default=0.0)
    a.add_argument('--bore', type=float, default=0.0)
    a.add_argument('--out', default='out/disc')
    g = a.parse_args()
    n, R, r, e = g.pins, g.pin_circle / 2, g.pin_dia / 2, g.ecc
    bad = check(n, R, r, e)
    if bad:
        raise SystemExit('作れない形：\n  ' + '\n  '.join(bad))
    prof = profile(n, R, r, e)
    gap, cx = mesh_gap(n, R, r, e, prof)
    holes = []
    if g.out_circle and g.out_pin_dia:
        hd = g.out_pin_dia + 2 * e
        if hd >= 2 * (g.out_circle / 2) * math.sin(math.pi / g.out_pins):
            raise SystemExit('出力の穴どうしがつながる（穴の円を大きく・ピンを細く・数を減らす）')
        holes = [((g.out_circle / 2) * math.cos(2 * math.pi * k / g.out_pins), (g.out_circle / 2) * math.sin(2 * math.pi * k / g.out_pins), hd) for k in range(g.out_pins)]
    if g.bore:
        holes.append((0.0, 0.0, g.bore))
    cut = offset_in(prof, g.clearance)
    os.makedirs(os.path.dirname(g.out) or '.', exist_ok=True)
    dxf(g.out + '.dxf', [cut], holes)
    ring = [(R * math.cos(2 * math.pi * k / n) - cx, R * math.sin(2 * math.pi * k / n), 2 * r) for k in range(n)]
    svg(g.out + '.svg', [cut], holes, ring)
    rmax, rmin = max(math.hypot(x, y) for x, y in prof), min(math.hypot(x, y) for x, y in prof)
    print(f'減速比 {n - 1}:1（ピン {n} 本・山 {n - 1}）  e×N÷R ＝ {e * n / R:.2f}')
    print(f'曲線板：外径 {2 * rmax:.2f} mm・谷の径 {2 * rmin:.2f} mm（山の高さ {rmax - rmin:.2f} ＝ 2e）')
    print(f'かみ合いの確かめ：ピンと形のすき間のいちばん小さい値 {gap:+.4f} mm（0 に近ければ正しい）')
    if holes:
        print(f'出力の穴：{g.out_pins} 個・直径 {g.out_pin_dia + 2 * e:.2f} mm（ピン {g.out_pin_dia} ＋ 2e）')
    print(f'書き出した：{g.out}.dxf・{g.out}.svg（赤い点線は外のピン。すき間 {g.clearance} mm）')


if __name__ == '__main__':
    main()
