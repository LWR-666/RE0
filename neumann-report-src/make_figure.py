from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

S = 2  # supersample factor
W, H = 1600, 1000
OUT = Path(r"C:\Users\29056\Desktop\RE0\neumann-report-src\figure1.png")

FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size * S, index=0)


img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)

INK = "#1f2937"
MUTED = "#4b5563"
CPU_FILL, CPU_LINE = "#eaf1fb", "#2f5597"
MEM_FILL, MEM_LINE = "#fff6e5", "#b8860b"
IO_FILL, IO_LINE = "#eaf6ee", "#2e7d4f"
BUS_FILL, BUS_LINE = "#f1f2f5", "#555555"
ACCENT = "#b42318"


def box(x0, y0, x1, y1, fill, outline, width=4, radius=18):
    d.rounded_rectangle(
        [x0 * S, y0 * S, x1 * S, y1 * S],
        radius=radius * S,
        fill=fill,
        outline=outline,
        width=width * S,
    )


def text(x, y, s, size=32, bold=False, color=INK, anchor="mm"):
    d.multiline_text(
        (x * S, y * S),
        s,
        font=font(size, bold),
        fill=color,
        anchor=anchor,
        align="center",
        spacing=8 * S,
    )


def arrow(x1, y1, x2, y2, color="#2f5597", width=5, both=False, dash=False):
    x1, y1, x2, y2 = x1 * S, y1 * S, x2 * S, y2 * S
    if dash:
        # simple dashed stroke
        import math

        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        step = 14 * S
        t = 0
        while t < length:
            a = (x1 + ux * t, y1 + uy * t)
            b = (x1 + ux * min(t + step, length), y1 + uy * min(t + step, length))
            d.line([a, b], fill=color, width=width * S)
            t += step * 2
    else:
        d.line([(x1, y1), (x2, y2)], fill=color, width=width * S)

    def head(px, py, ux, uy):
        size = 17 * S
        left = (px - ux * size - uy * size * 0.55, py - uy * size + ux * size * 0.55)
        right = (px - ux * size + uy * size * 0.55, py - uy * size - ux * size * 0.55)
        d.polygon([(px, py), left, right], fill=color)

    import math

    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    head(x2, y2, ux, uy)
    if both:
        head(x1, y1, -ux, -uy)


# annotation
text(80, 64, "单总线结构：任意时刻只有一对部件能使用总线", 28, False, ACCENT, anchor="lm")

# CPU container
box(90, 130, 720, 790, CPU_FILL, CPU_LINE, 4, 20)
text(405, 180, "中央处理器（CPU）", 40, True, CPU_LINE)

# internal units
box(130, 230, 680, 395, "white", CPU_LINE, 3, 14)
text(405, 275, "控制器 CU", 36, True, INK)
text(405, 340, "PC · IR · 指令译码 · 时序", 30, False, MUTED)

box(130, 425, 680, 590, "white", CPU_LINE, 3, 14)
text(405, 470, "运算器 ALU", 36, True, INK)
text(405, 535, "算术运算 · 逻辑运算", 30, False, MUTED)

box(130, 620, 680, 755, "white", CPU_LINE, 3, 14)
text(405, 665, "寄存器组", 36, True, INK)
text(405, 720, "通用寄存器 · 状态字", 30, False, MUTED)

# memory
box(980, 150, 1500, 560, MEM_FILL, MEM_LINE, 4, 20)
text(1240, 210, "主存储器", 40, True, MEM_LINE)
text(1240, 280, "指令 + 数据", 34, True, INK)
text(1240, 350, "共用同一地址空间", 30, False, MUTED)
text(1240, 420, "按地址读写，容量大、速度慢", 28, False, MUTED)
text(1240, 480, "（内存 / DRAM）", 26, False, MUTED)

# IO
box(980, 640, 1210, 780, IO_FILL, IO_LINE, 4, 16)
text(1095, 710, "输入设备", 34, True, IO_LINE)

box(1270, 640, 1500, 780, IO_FILL, IO_LINE, 4, 16)
text(1385, 710, "输出设备", 34, True, IO_LINE)

# bus
box(140, 868, 1460, 925, BUS_FILL, BUS_LINE, 3, 12)
text(800, 896, "系统总线：地址总线 · 数据总线 · 控制总线", 28, True, "#374151")

# connectors
arrow(405, 790, 405, 868, CPU_LINE, 6, both=True)
text(430, 830, "控制 / 状态", 24, False, MUTED, anchor="lm")

arrow(1240, 560, 1240, 868, MEM_LINE, 6, both=True)
text(1262, 600, "取指 / 取数", 24, False, MUTED, anchor="lm")

arrow(1095, 780, 1095, 868, IO_LINE, 5, both=True)
arrow(1385, 780, 1385, 868, IO_LINE, 5, both=True)

# bottleneck note
text(800, 965, "瓶颈：CPU 与主存之间的搬运速度，决定了整机的上限", 28, True, ACCENT)

out = img.resize((W, H), Image.LANCZOS)
out.save(OUT, "PNG")
print(OUT)
