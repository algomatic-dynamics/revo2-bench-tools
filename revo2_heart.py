"""Revo2の指で、両手のハートの形を作る(卓上用)。revo2_janken.pyと同じフォルダに置く

  python3 revo2_heart.py --left /dev/ttyUSB0 --right /dev/ttyUSB1
  python3 revo2_heart.py --left /dev/ttyUSB0 --hold 10   # 片手だけ。形を10秒保つ
"""
import argparse
import time

from revo2_janken import ID, Revo2, open_hand

HEART = [0, 900, 550, 620, 570, 420]  # 親指の曲げ・親指の回し・人差し指・中指・薬指・小指
ROT_MAX = 1000  # この形だけ、親指の回しの上限(500)を外す。四指は、HEARTの値より深く曲げない


def make_heart(hands) -> None:
    for h in hands:
        h.set_pos(HEART[:2] + [0, 0, 0, 0], rot_max=ROT_MAX)  # 先に、親指を伸ばしたまま回す
    time.sleep(0.8)
    for h in hands:
        h.set_pos(HEART, rot_max=ROT_MAX)  # 次に、四指を途中まで曲げる
    time.sleep(0.7)


def open_heart(hands) -> None:
    """先に四指を開き、その後で親指を戻す"""
    for h in hands:
        h.set_pos(h.get_pos()[:2] + [0, 0, 0, 0], rot_max=ROT_MAX)
    time.sleep(0.7)
    for h in hands:
        h.set_pos([0, 0, 0, 0, 0, 0])
    time.sleep(0.8)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--left", help="左手のポート")
    ap.add_argument("--right", help="右手のポート")
    ap.add_argument("--hold", type=float, default=5.0, help="形を保つ秒数")
    a = ap.parse_args()
    hands = [Revo2(port, ID[side]) for side, port in (("left", a.left), ("right", a.right)) if port]
    if not hands:
        ap.error("--leftか--rightで、ポートを指定してください")
    for h in hands:
        open_hand(h)
    try:
        make_heart(hands)
        time.sleep(a.hold)
    finally:
        open_heart(hands)  # 途中で止めた時も、四指から開く
