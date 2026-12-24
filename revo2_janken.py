"""Revo2の指だけで、じゃんけんをする(卓上用)

  python3 revo2_janken.py /dev/ttyUSB0 --hand left          # 出す手は、くじで決まる
  python3 revo2_janken.py /dev/ttyUSB1 --hand right --te c  # g = グー、c = チョキ、p = パー
"""
import argparse
import random
import time

import serial  # pip install pyserial

ID = {"left": 126, "right": 127}
NAME = {"g": "グー", "c": "チョキ", "p": "パー"}
THUMB_ROT_MAX = 500  # 親指の回しの上限。これより回すと、閉じてくる指に引っかかる
FIST = [700, 500, 950, 950, 950, 950]  # 親指の曲げ・親指の回し・人差し指・中指・薬指・小指


def crc16(b: bytes) -> bytes:
    c = 0xFFFF
    for x in b:
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if c & 1 else c >> 1
    return bytes([c & 0xFF, c >> 8])


class Revo2:
    def __init__(self, port: str, slave_id: int):
        self.id = slave_id
        self.ser = serial.Serial(port, 460800, timeout=0.05)
        self._xfer(bytes([0x06]) + (937).to_bytes(2, "big") + bytes(2), 8)  # 位置の単位を0〜1000にする

    def _xfer(self, pdu: bytes, n: int) -> bytes:
        body = bytes([self.id]) + pdu
        self.ser.reset_input_buffer()
        self.ser.write(body + crc16(body))
        r = self.ser.read(n)
        if len(r) < n or crc16(r[:-2]) != r[-2:]:
            raise RuntimeError(f"応答がおかしい: {r.hex() or 'なし(ポートと--handの組み合わせ・電源を確かめる)'}")
        return r

    def get_pos(self) -> list:
        """今の位置(0 = 全開、1000 = 全閉)を読む"""
        r = self._xfer(bytes([0x04]) + (2000).to_bytes(2, "big") + (6).to_bytes(2, "big"), 17)
        return [int.from_bytes(r[3 + 2 * i:5 + 2 * i], "big") for i in range(6)]

    def set_pos(self, pos, ms: int = 1, rot_max: int = THUMB_ROT_MAX) -> None:
        """6つの軸の目標を書く。時間を短くすると、最速で動く"""
        pos = [pos[0], min(pos[1], rot_max)] + list(pos[2:])
        vals = [v for p in pos for v in (int(p), ms)]
        self._xfer(bytes([0x10]) + (1010).to_bytes(2, "big") + (12).to_bytes(2, "big") + bytes([24])
                   + b"".join(v.to_bytes(2, "big") for v in vals), 8)


def open_hand(h: Revo2) -> None:
    """今の形から開く。先に親指の曲げだけを開き、次に四指、最後に親指の回しを戻す"""
    p = h.get_pos()
    h.set_pos([0] + p[1:])
    time.sleep(0.6)
    h.set_pos([0, p[1], 0, 0, 0, 0])
    time.sleep(0.9)
    h.set_pos([0, 0, 0, 0, 0, 0])
    time.sleep(0.5)


def make_fist(h: Revo2) -> None:
    """開いた手から握る。四指を先に閉じて、その上に親指を乗せる"""
    h.set_pos([0, 0] + FIST[2:])
    time.sleep(0.5)
    h.set_pos(FIST)
    time.sleep(0.7)


def janken(h: Revo2, te: str) -> None:
    open_hand(h)
    print("さいしょは、グー!")
    make_fist(h)
    time.sleep(0.5)
    print("じゃん、")
    if te != "g":
        h.set_pos([0] + FIST[1:])  # 先に、親指の曲げだけを開く
    time.sleep(0.6)
    print("けん、")
    if te == "p":
        h.set_pos([0, 0, 0, 0, 0, 0])
    if te == "c":
        h.set_pos([0, 500, 0, 0, 950, 950])  # 人差し指と中指だけを開く
    time.sleep(0.7)
    print("ぽん!", NAME[te])
    if te == "c":
        h.set_pos([700, 500, 0, 0, 950, 950])  # 親指を、薬指と小指の上へ戻す
    time.sleep(2.0)
    open_hand(h)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("port")
    ap.add_argument("--hand", choices=["left", "right"], required=True)
    ap.add_argument("--te", choices=["g", "c", "p"], default=random.choice("gcp"))
    a = ap.parse_args()
    janken(Revo2(a.port, ID[a.hand]), a.te)
