from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import json, os, tempfile

def get_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/PingFang.ttc"
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

def make_history_image(rows):
    width = 900
    row_h = 76
    header_h = 150
    rows = rows[:18]
    height = header_h + row_h * len(rows) + 40
    img = Image.new("RGB", (width, height), "#101827")
    d = ImageDraw.Draw(img)
    title = get_font(38, True)
    head = get_font(22, True)
    body = get_font(23)
    d.text((36, 28), "PC28 DRAW HISTORY", font=title, fill="#FFFFFF")
    d.text((38, 88), "Recent 3 days · Historical results", font=get_font(19), fill="#9FB0C8")
    y = header_h
    d.rounded_rectangle((24, y, width-24, y+54), radius=12, fill="#23334A")
    d.text((44, y+13), "PERIOD", font=head, fill="#FFFFFF")
    d.text((340, y+13), "NUMBERS", font=head, fill="#FFFFFF")
    d.text((570, y+13), "SUM", font=head, fill="#FFFFFF")
    d.text((690, y+13), "RESULT", font=head, fill="#FFFFFF")
    y += 64
    for row in rows:
        nums = row["numbers"]
        total = sum(nums)
        size = "大" if total >= 14 else "小"
        parity = "单" if total % 2 else "双"
        d.rounded_rectangle((24, y, width-24, y+64), radius=10, fill="#182438")
        d.text((44, y+18), str(row["period"])[:18], font=body, fill="#EAF0F8")
        d.text((340, y+18), " + ".join(map(str, nums)), font=body, fill="#7DD3FC")
        d.text((590, y+18), str(total), font=body, fill="#FFFFFF")
        d.text((690, y+18), f"{size}{parity}", font=body, fill="#A7F3D0")
        y += row_h
    fd, path = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    img.save(path, "PNG")
    return path
