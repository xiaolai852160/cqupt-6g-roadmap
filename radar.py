# -*- coding: utf-8 -*-
"""能力雷达图：现在 vs 岗位要求（自评，满分 100）
输出 assets/能力雷达.png
"""
import os, math
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

SS = 2
W, H = 1200 * SS, 980 * SS
NAVY = (11, 46, 89)
TEAL = (0, 138, 138)
GRAY = (68, 74, 82)
LG = (226, 231, 237)
AX = (186, 194, 203)
FONT = r"C:\Windows\Fonts\msyh.ttc"

def f(size):
    return ImageFont.truetype(FONT, int(size * SS), index=0)

class SD:
    def __init__(self, dr): self.d = dr
    def line(self, xy, fill=None, width=1, joint=None):
        self.d.line([(x * SS, y * SS) for x, y in xy], fill=fill, width=max(1, int(width * SS)), joint=joint)
    def polygon(self, xy, fill=None, outline=None, width=1):
        self.d.polygon([(x * SS, y * SS) for x, y in xy], fill=fill, outline=outline)
        if outline and width > 1:
            self.d.line([(x * SS, y * SS) for x, y in xy + [xy[0]]], fill=outline, width=max(1, int(width * SS)))
    def ellipse(self, box, outline=None, fill=None, width=1):
        self.d.ellipse([v * SS for v in box], outline=outline, fill=fill, width=max(1, int(width * SS)))
    def text(self, xy, s, size=18, color=GRAY, anchor="la"):
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=f(size), fill=color, anchor=anchor)

img = Image.new("RGB", (W, H), (255, 255, 255))
sd = SD(ImageDraw.Draw(img))

CX, CY, R = 600, 500, 300
DIMS = ["数理与信号处理", "编程与仿真", "通信协议", "科研产出", "工程实践"]
NEED = [85, 85, 85, 70, 80]
NOW  = [70, 35, 10, 5, 65]
N = len(DIMS)

def pt(i, ratio):
    a = math.radians(-90 + 360.0 / N * i)
    return (CX + R * ratio * math.cos(a), CY + R * ratio * math.sin(a))

# 网格
for ring in (0.2, 0.4, 0.6, 0.8, 1.0):
    sd.polygon([pt(i, ring) for i in range(N)], outline=AX if ring < 1.0 else (160, 168, 178), width=1.2)
for i in range(N):
    sd.line([(CX, CY), pt(i, 1.0)], fill=LG, width=1.2)

# 刻度（20/40/60/80/100）
for ring in (0.2, 0.4, 0.6, 0.8, 1.0):
    x, y = pt(0, ring)
    sd.text((x + 8, y - 2), "%d" % int(ring * 100), 13, (150, 158, 168))

# 数据
need_pts = [pt(i, NEED[i] / 100.0) for i in range(N)]
now_pts = [pt(i, NOW[i] / 100.0) for i in range(N)]
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
osd = SD(ImageDraw.Draw(ov))
osd.polygon(now_pts, fill=TEAL + (58,))
img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
sd = SD(ImageDraw.Draw(img))
sd.polygon(now_pts, outline=TEAL, width=2.6)
sd.polygon(need_pts, outline=NAVY, width=2.4)

for i in range(N):
    for p, c in ((need_pts[i], NAVY), (now_pts[i], TEAL)):
        r = 6
        sd.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 255, 255), outline=c, width=2)

# 标签
for i, name in enumerate(DIMS):
    x, y = pt(i, 1.16)
    lines = [name[:2], name[2:]] if len(name) > 4 else [name]
    anchor = "ma"
    if abs(x - CX) < 40:
        dy = -46 if y < CY else 22
    else:
        dy = -20
    for j, ln in enumerate(lines):
        sd.text((x, y + dy + j * 24), ln, 21, NAVY, anchor=anchor)

# 图例（左上）
lx, ly = 130, 120
sd.line([(lx, ly), (lx + 46, ly)], fill=NAVY, width=2.4)
sd.text((lx + 58, ly - 13), "岗位要求（2026 校招 JD）", 18, GRAY)
p = (lx + 23, ly + 40)
sd.polygon([(p[0] - 16, p[1]), (p[0], p[1] - 14), (p[0] + 16, p[1]), (p[0], p[1] + 14)], fill=TEAL + (70,), outline=TEAL, width=2)
sd.text((lx + 58, ly + 27), "现在的我（自评）", 18, GRAY)

sd.text((130, 862), "自评依据：高考数学 131 / 大一期中 93；闭环控制项目已跑通 + 机器人全国二等奖；协议与科研为零起点", 15, (140, 148, 158))
sd.text((130, 898), "口径：100 分 = 达到 2026 校招 JD 硬性要求，0 = 未接触。两年后目标：数理 90 / 仿真 75 / 协议 60 / 科研 40 / 工程 80", 15, (140, 148, 158))

img = img.resize((W // SS, H // SS), Image.LANCZOS)
img = img.crop((0, 0, 1200, 838))
p = os.path.join(OUT, "能力雷达.png")
img.save(p)
print("saved", p)
