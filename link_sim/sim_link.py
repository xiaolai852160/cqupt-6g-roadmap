# -*- coding: utf-8 -*-
"""QPSK/AWGN 链路仿真 + 出图（numpy + Pillow，无需 matplotlib）
输出 assets/链路仿真.png（1600x900，2 倍超采样）
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

SS = 2
W, H = 1600 * SS, 760 * SS
NAVY = (11, 46, 89)
TEAL = (0, 138, 138)
GRAY = (68, 74, 82)
LG = (226, 231, 237)
AX = (150, 158, 168)
WHITE = (255, 255, 255)
FONT = r"C:\Windows\Fonts\msyh.ttc"

def f(size):
    return ImageFont.truetype(FONT, int(size * SS), index=0)

class SD:
    """按未缩放坐标作图的 ImageDraw 包装"""
    def __init__(self, dr): self.d = dr
    def line(self, xy, fill=None, width=1, joint=None):
        self.d.line([(x * SS, y * SS) for x, y in xy], fill=fill, width=max(1, int(width * SS)), joint=joint)
    def rectangle(self, box, outline=None, fill=None, width=1):
        self.d.rectangle([v * SS for v in box], outline=outline, fill=fill, width=max(1, int(width * SS)))
    def ellipse(self, box, outline=None, fill=None, width=1):
        self.d.ellipse([v * SS for v in box], outline=outline, fill=fill, width=max(1, int(width * SS)))
    def text(self, xy, s, size=18, color=GRAY, anchor="la"):
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=f(size), fill=color, anchor=anchor)

img = Image.new("RGB", (W, H), WHITE)
sd = SD(ImageDraw.Draw(img))

# ------------------------------------------------------------------ 仿真
rng = np.random.default_rng(20261202)

def qpsk_mod(bits):
    i = bits[0::2] * 2.0 - 1.0
    q = bits[1::2] * 2.0 - 1.0
    return (i + 1j * q) / math.sqrt(2)

def awgn(x, ebn0_db):
    esn0 = 2 * 10 ** (ebn0_db / 10)
    sigma = math.sqrt((1.0 / esn0) / 2)
    return x + sigma * (rng.standard_normal(x.size) + 1j * rng.standard_normal(x.size))

def ber_sim(ebn0_db, nsym=400000):
    bits = rng.integers(0, 2, nsym * 2)
    rx = awgn(qpsk_mod(bits), ebn0_db)
    hat = np.empty_like(bits)
    hat[0::2] = (rx.real > 0).astype(int)
    hat[1::2] = (rx.imag > 0).astype(int)
    return float(np.mean(bits != hat))

def qfunc(x): return 0.5 * math.erfc(x / math.sqrt(2))

const_rx = awgn(qpsk_mod(rng.integers(0, 2, 260)), 10.0)
xs = [0, 2, 4, 6, 8, 10]
theory = [qfunc(math.sqrt(2 * 10 ** (x / 10))) for x in xs]
sim = [ber_sim(x) for x in xs]

# ------------------------------------------------------------------ 标题
# ------------------------------------------------------------------ 左：星座图
LX, LY, LS = 120, 118, 470
cx, cy, half = LX + LS / 2, LY + LS / 2, LS / 2
RANGE = 1.35

for k in range(-4, 5):
    v = k / 4.0
    sd.line([(cx + v * half, LY), (cx + v * half, LY + LS)], fill=LG, width=1)
    sd.line([(LX, cy + v * half), (LX + LS, cy + v * half)], fill=LG, width=1)
sd.rectangle([LX, LY, LX + LS, LY + LS], outline=(185, 193, 202), width=1.6)
sd.line([(LX, cy), (LX + LS, cy)], fill=AX, width=1)
sd.line([(cx, LY), (cx, LY + LS)], fill=AX, width=1)

cloud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
cs = SD(ImageDraw.Draw(cloud))
for z in const_rx:
    px = cx + z.real * half / RANGE
    py = cy - z.imag * half / RANGE
    r = 9
    cs.ellipse([px - r, py - r, px + r, py + r], fill=TEAL + (105,))
img = Image.alpha_composite(img.convert("RGBA"), cloud).convert("RGB")
sd = SD(ImageDraw.Draw(img))

for sx in (-1, 1):
    for sy in (-1, 1):
        px = cx + sx * 0.7071 * half / RANGE
        py = cy - sy * 0.7071 * half / RANGE
        r = 8
        sd.ellipse([px - r, py - r, px + r, py + r], outline=NAVY, width=2.4)

sd.text((LX, LY - 34), "星座图 ·  Eb/N0 = 10 dB ·  260 个符号", 17, GRAY)
sd.text((LX + LS - 44, cy + 10), "Re", 16, GRAY)
sd.text((LX + 8, LY + 10), "Im", 16, GRAY)

# ------------------------------------------------------------------ 右：BER
RX, RY, RW, RH = 770, 118, 690, 470
YMIN, YMAX = 1e-6, 1.0

def X(v): return RX + v / 10.0 * RW
def Y(v):
    v = max(min(v, YMAX), YMIN)
    return RY + RH - (math.log10(v) - math.log10(YMIN)) / (math.log10(YMAX) - math.log10(YMIN)) * RH

for e in range(-6, 1):
    y = Y(10 ** e)
    sd.line([(RX, y), (RX + RW, y)], fill=LG, width=1)
    sd.text((RX - 12, y), "1e%d" % e, 15, (120, 128, 138), anchor="rm")
for v in xs:
    sd.line([(X(v), RY), (X(v), RY + RH)], fill=LG, width=1)
    sd.text((X(v), RY + RH + 14), "%d" % v, 15, (120, 128, 138), anchor="ma")

sd.rectangle([RX, RY, RX + RW, RY + RH], outline=(185, 193, 202), width=1.6)
sd.line([(X(x), Y(y)) for x, y in zip(xs, theory)], fill=NAVY, width=2.6, joint="curve")
for x, y in zip(xs, sim):
    px, py = X(x), Y(y)
    r = 8
    sd.ellipse([px - r, py - r, px + r, py + r], fill=TEAL, outline=WHITE, width=1.4)

sd.text((RX, RY - 34), "误码率 BER  ·  每个点 40 万符号蒙特卡洛", 17, GRAY)
sd.text((RX + RW / 2, RY + RH + 46), "Eb/N0  (dB)", 17, GRAY, anchor="ma")
sd.text((RX - 96, RY + RH / 2), "BER", 17, GRAY, anchor="mm")

# 图例（右上）
lx, ly = RX + 430, RY + 26
sd.rectangle([lx - 16, ly - 18, RX + RW - 18, ly + 58], outline=(215, 220, 226), fill=WHITE, width=1)
sd.line([(lx, ly), (lx + 44, ly)], fill=NAVY, width=2.6)
sd.text((lx + 54, ly - 10), "理论值 Q(√(2Eb/N0))", 15, GRAY)
px, py = lx + 22, ly + 34
r = 8
sd.ellipse([px - r, py - r, px + r, py + r], fill=TEAL, outline=WHITE, width=1.4)
sd.text((lx + 54, py - 10), "实测值", 15, GRAY)

sd.text((120, 690), "数据来源：sim_link.py 生成（numpy 蒙特卡洛，随机种子固定，参数可复现）", 15, (140, 148, 158))

img = img.resize((W // SS, H // SS), Image.LANCZOS)
img = img.crop((78, 42, 1520, 726))
p = os.path.join(OUT, "链路仿真.png")
img.save(p)
print("saved", p)
print("theory:", ["%.3g" % t for t in theory])
print("sim   :", ["%.3g" % t for t in sim])
