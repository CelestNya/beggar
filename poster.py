"""把光秃秃的二维码做成一张投喂海报：金额、平台、有效期、感谢语都在上面。

依赖 Pillow；中文字体走 Noto Sans/Serif CJK。字体找不到就退回默认字体，
排版塌一点也不至于发不出去。
"""

from __future__ import annotations

import time
from pathlib import Path

FONT_DIR = "/usr/share/fonts/opentype/noto"
F_SANS_B = f"{FONT_DIR}/NotoSansCJK-Bold.ttc"
F_SANS = f"{FONT_DIR}/NotoSansCJK-Regular.ttc"
F_SERIF = f"{FONT_DIR}/NotoSerifCJK-Regular.ttc"

W, H = 800, 1000
BG_TOP = (255, 243, 246)
BG_BOTTOM = (255, 226, 236)
INK = (91, 74, 82)
PINK = (232, 106, 139)
GREY = (150, 132, 140)


def _font(path: str, size: int, index: int = 2):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.load_default()


def _gradient():
    from PIL import Image
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = c
    return img


def make_poster(qr_path: str, out_path: str, amount: str, expire_at: float | int,
                order_id: str = "", platform: str = "DeepSeek",
                thanks: str = "谢谢投喂喵～糖分已经收到了",
                title: str = "给晴月投喂", tz_offset_hours: int = 8) -> str:
    from PIL import Image, ImageDraw

    canvas = _gradient()
    d = ImageDraw.Draw(canvas)

    f_tag = _font(F_SANS, 26)
    f_title = _font(F_SANS_B, 54)
    f_amount = _font(F_SANS_B, 62)
    f_info = _font(F_SANS, 24)
    f_thanks = _font(F_SERIF, 30)
    f_foot = _font(F_SANS, 20)

    d.text((W // 2, 78), f"{platform} 饭钱罐子", font=f_tag, fill=GREY, anchor="mm")
    d.text((W // 2, 148), title, font=f_title, fill=INK, anchor="mm")

    try:
        shown = f"{float(amount):.2f}"
    except Exception:
        shown = str(amount)
    d.text((W // 2, 222), f"¥ {shown}", font=f_amount, fill=PINK, anchor="mm")

    card = (70, 272, W - 70, 272 + 520)
    shadow = (card[0] + 4, card[1] + 8, card[2] + 4, card[3] + 8)
    d.rounded_rectangle(shadow, radius=32, fill=(238, 214, 223))
    d.rounded_rectangle(card, radius=32, fill=(255, 255, 255))

    qr = Image.open(qr_path).convert("RGB")
    qr = qr.resize((420, 420), Image.NEAREST)
    qx = (W - 420) // 2
    qy = card[1] + 50
    canvas.paste(qr, (qx, qy))

    tail = (order_id or "")[-6:]
    small = f"微信扫码 · 订单 …{tail}" if tail else "扫码投喂"
    d.text((W // 2, card[3] - 42), small, font=f_info, fill=GREY, anchor="mm")

    try:
        exp = time.strftime("%m-%d %H:%M", time.gmtime(int(expire_at) + int(tz_offset_hours) * 3600))
    except Exception:
        exp = "2 小时内"
    d.text((W // 2, 848), f"有效期至 {exp}", font=f_info, fill=INK, anchor="mm")

    y = 900
    for line in str(thanks).split("\n")[:3]:
        d.text((W // 2, y), line.strip(), font=f_thanks, fill=PINK, anchor="mm")
        y += 44

    d.text((W // 2, H - 26), "晴月 · CelestMoon", font=f_foot, fill=GREY, anchor="mm")

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, "PNG")
    return str(out)
