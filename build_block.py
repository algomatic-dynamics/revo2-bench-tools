"""Revo2を卓上に立てるためのブロック(G1の手首の代わり)を作る。

G1用の取り付けアダプタは、コの字の形をしていて、片方の壁の4つの穴(M3)でG1の手首に付く。
このブロックは、その2枚の壁の間に入り、手首の代わりにアダプタを受ける。

- アダプタの4つの穴からのM3のねじを、ブロックに埋めたM3のナット4個で受ける(ナットは横の溝から差し込む)
- 端の面の穴から、雲台のねじ(1/4インチ)が入る。受けるナットは、横の溝から差し込む。カメラ用の雲台に載せると、ハンドが上を向く
- 座標は、アダプタの図面に合わせてある(ハンドの軸 = +Y、アダプタに当たる面 = -Zの側)

実行: python3 build_block.py  → revo2_bracket_block.stl / .step(CadQueryが要る: pip install cadquery)
印刷: アダプタに当たる面(M3のねじの穴が4つある面)を下にする。サポートは要らない
"""
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- 寸法(mm) ----
Z_PAD = -24.0          # アダプタの取り付けの面に当たる面
Z_TOP = 19.0           # 反対側の壁の手前
X_HALF = 17.0
Y0, Y1 = 15.0, 75.0
HOLES = [(0.0, 42.5), (0.0, 59.5), (8.5, 51.0), (-8.5, 51.0)]   # アダプタのM3の穴(直径17mmの円の上に4つ)
M3_CLEAR = 3.4
M3_NUT_AF = 5.8        # M3のナットの二面幅5.5 + すき間
M3_NUT_T = 2.8         # ナットの厚み2.4 + すき間
M3_FLOOR = 0.8         # 面からナットまで
M3_DEPTH = 8.0         # ねじの逃げ穴の深さ(面から)
Q_NUT_AF = 11.4        # 1/4インチのナットの溝
Q_SLOT_T = 6.0
Q_FLOOR = 2.5
Q_STUD_D = 6.8
Z_MID = (Z_PAD + Z_TOP) / 2


def build():
    blk = cq.Workplane("XY").box(2 * X_HALF, Y1 - Y0, Z_TOP - Z_PAD, centered=False) \
        .translate((-X_HALF, Y0, Z_PAD))
    # M3: 通し穴と、横から差し込むナットの溝
    for x, y in HOLES:
        hole = cq.Workplane("XY", origin=(x, y, Z_PAD - 1)).circle(M3_CLEAR / 2).extrude(M3_DEPTH + 1)
        side = 1 if x > 0 else (-1 if x < 0 else (1 if y < 51 else -1))
        x_end = side * (X_HALF + 1)
        slot = cq.Workplane("XY").box(abs(x_end - x), M3_NUT_AF, M3_NUT_T, centered=False) \
            .translate((min(x, x_end), y - M3_NUT_AF / 2, Z_PAD + M3_FLOOR))
        hexp = cq.Workplane("XY", origin=(x, y, Z_PAD + M3_FLOOR)) \
            .polygon(6, M3_NUT_AF / math.cos(math.radians(30))).extrude(M3_NUT_T)
        blk = blk.cut(hole).cut(slot).cut(hexp)
    # 1/4インチ: 端の面から雲台のねじが入る。ナットは+Xの側から差し込む
    qslot = cq.Workplane("XY").box(X_HALF + 1, Q_SLOT_T, Q_NUT_AF, centered=False) \
        .translate((0, Y0 + Q_FLOOR, Z_MID - Q_NUT_AF / 2))
    qhex = (cq.Workplane("XZ", origin=(0, Y0 + Q_FLOOR + Q_SLOT_T, 0)).center(0, Z_MID)
            .polygon(6, Q_NUT_AF / math.cos(math.radians(30))).extrude(Q_SLOT_T))
    stud = cq.Workplane("XZ", origin=(0, Y0 + Q_FLOOR + Q_SLOT_T + 8, 0)).center(0, Z_MID) \
        .circle(Q_STUD_D / 2).extrude(Q_FLOOR + Q_SLOT_T + 9)
    return blk.cut(qslot).cut(qhex).cut(stud)


if __name__ == "__main__":
    blk = build()
    bb = blk.val().BoundingBox()
    print(f"大きさ {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm、体積 {blk.val().Volume() / 1000:.1f} cm^3")
    cq.exporters.export(blk, os.path.join(HERE, "revo2_bracket_block.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(blk, os.path.join(HERE, "revo2_bracket_block.step"))
