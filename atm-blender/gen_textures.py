"""
Pure-Python crisp Lockopia Ligne-Claire PNG texture generator (zero PIL/numpy dependency).
Generates 512x512 flat-graphic textures with razor-sharp thin ink lines, grout seams,
brick mortar, steel rivets, hazard chevrons, ATM UI, and $100 bills.
"""

import struct
import zlib
from pathlib import Path


def write_png(path: Path, w: int, h: int, rgb_bytes: bytearray):
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride:(y + 1) * stride])
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    path.write_bytes(png)


def hex3(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def canvas(w: int, h: int, col):
    buf = bytearray(w * h * 3)
    buf[0::3] = bytes([col[0]]) * (w * h)
    buf[1::3] = bytes([col[1]]) * (w * h)
    buf[2::3] = bytes([col[2]]) * (w * h)
    return buf


def rect(buf, w, h, x0, y0, x1, y1, col):
    x0 = max(0, int(x0))
    y0 = max(0, int(y0))
    x1 = min(w, int(x1))
    y1 = min(h, int(y1))
    r, g, b = col
    row = bytes((r, g, b)) * max(0, x1 - x0)
    if not row:
        return
    for y in range(y0, y1):
        i = (y * w + x0) * 3
        buf[i:i + len(row)] = row


def circle(buf, w, h, cx, cy, rad, col):
    r2 = rad * rad
    for y in range(max(0, int(cy - rad)), min(h, int(cy + rad + 1))):
        dy2 = (y - cy) ** 2
        for x in range(max(0, int(cx - rad)), min(w, int(cx + rad + 1))):
            if (x - cx) ** 2 + dy2 <= r2:
                i = (y * w + x) * 3
                buf[i] = col[0]
                buf[i + 1] = col[1]
                buf[i + 2] = col[2]


# Minimal crisp 5x7 bitmap font for ATM UI & $100 bills
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "M": ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10001", "10101", "11011", "10001"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    " ": ["00000"] * 7,
}


def draw_text(buf, w, h, txt, x0, y0, scale, col):
    x = x0
    for ch in txt.upper():
        g = FONT.get(ch, FONT[" "])
        for ry, row in enumerate(g):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(buf, w, h, x + rx * scale, y0 + ry * scale,
                         x + (rx + 1) * scale, y0 + (ry + 1) * scale, col)
        x += 6 * scale


def generate_all(out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    S = 512

    # 1. Warm cream ashlar stone block wall (exact Lockopia hospital/White House look!)
    b = canvas(S, S, hex3("#efe6d5"))
    grout = hex3("#bdb3a0")
    ink = hex3("#2c2a26")
    for row in range(8):
        y = row * 64
        alt = hex3("#ebe0cc") if row % 2 == 0 else hex3("#f2eadb")
        rect(b, S, S, 0, y, S, y + 64, alt)
        rect(b, S, S, 0, y, S, y + 3, grout)
        off = 64 if row % 2 == 1 else 0
        for col in range(4):
            x = (col * 128 + off) % S
            rect(b, S, S, x, y, x + 3, y + 64, grout)
    p = out_dir / "bank_stone.png"
    write_png(p, S, S, b)
    paths["bank_stone"] = p

    # 2. Terracotta brick courses (exact Lockopia stadium STAFF wall look!)
    b = canvas(S, S, hex3("#e27f4b"))
    mortar = hex3("#b85d31")
    for row in range(16):
        y = row * 32
        off = 32 if row % 2 == 1 else 0
        for c in range(8):
            x = (c * 64 + off) % S
            shade = hex3("#e68550") if (row + c) % 3 == 0 else (hex3("#da7440") if (row + c) % 3 == 1 else hex3("#e07c47"))
            rect(b, S, S, x + 2, y + 2, min(S, x + 62), y + 30, shade)
        rect(b, S, S, 0, y, S, y + 3, mortar)
    p = out_dir / "brick_wall.png"
    write_png(p, S, S, b)
    paths["brick_wall"] = p

    # 3. Crisp sidewalk square concrete tile grid with subtle dot corners (Lockopia signature!)
    b = canvas(S, S, hex3("#dad6cc"))
    tile_ln = hex3("#9e998f")
    dot_c = hex3("#b8b2a7")
    for i in range(4):
        p0 = i * 128
        rect(b, S, S, 0, p0, S, p0 + 4, tile_ln)
        rect(b, S, S, p0, 0, p0 + 4, S, tile_ln)
        for j in range(4):
            circle(b, S, S, p0 + 64, j * 128 + 64, 5, dot_c)
    p = out_dir / "sidewalk_tile.png"
    write_png(p, S, S, b)
    paths["sidewalk_tile"] = p

    # 4. Warm wood plank floor (exact Lockopia hospital room & clothing shop look!)
    b = canvas(S, S, hex3("#c48f5a"))
    seam = hex3("#3d2817")
    for row in range(8):
        y = row * 64
        tone = hex3("#c7935e") if row % 3 == 0 else (hex3("#bd8752") if row % 3 == 1 else hex3("#cc9964"))
        rect(b, S, S, 0, y, S, y + 64, tone)
        rect(b, S, S, 0, y, S, y + 3, seam)
        jx = ((row * 173) + 90) % S
        rect(b, S, S, jx, y, jx + 3, y + 64, seam)
    p = out_dir / "wood_floor.png"
    write_png(p, S, S, b)
    paths["wood_floor"] = p

    # 5. Riveted steel vault panel (exact Lockopia alien room look!)
    b = canvas(S, S, hex3("#5e6b7c"))
    seam_s = hex3("#1d232b")
    riv = hex3("#2c3440")
    for i in range(2):
        p0 = i * 256
        rect(b, S, S, 0, p0, S, p0 + 5, seam_s)
        rect(b, S, S, p0, 0, p0 + 5, S, seam_s)
        for j in range(2):
            q0 = j * 256
            for rx in (22, 234):
                for ry in (22, 234):
                    circle(b, S, S, p0 + rx, q0 + ry, 7, riv)
    p = out_dir / "steel_rivets.png"
    write_png(p, S, S, b)
    paths["steel_rivets"] = p

    # 6. Yellow/Black hazard chevron stripe (exact Lockopia White House wall lip!)
    b = canvas(S, S, hex3("#f2c22e"))
    blk = hex3("#1c1d21")
    for y in range(S):
        for x in range(S):
            if ((x + y) // 48) % 2 == 0:
                i = (y * S + x) * 3
                b[i] = blk[0]
                b[i + 1] = blk[1]
                b[i + 2] = blk[2]
    p = out_dir / "hazard.png"
    write_png(p, S, S, b)
    paths["hazard"] = p

    # 7. Crisp illustrated ATM Screen UI ($400 WITHDRAW)
    b = canvas(S, S, hex3("#22b8eb"))
    rect(b, S, S, 18, 18, S - 18, S - 18, hex3("#32c9f7"))
    rect(b, S, S, 18, 18, S - 18, 108, hex3("#153d6e"))
    draw_text(b, S, S, "BANK ATM", 88, 38, 7, hex3("#ffffff"))
    draw_text(b, S, S, "$400", 120, 165, 12, hex3("#ffffff"))
    rect(b, S, S, 64, 310, S - 64, 404, hex3("#20c95e"))
    rect(b, S, S, 64, 310, S - 64, 316, hex3("#0a0a0c"))
    rect(b, S, S, 64, 398, S - 64, 404, hex3("#0a0a0c"))
    rect(b, S, S, 64, 310, 70, 404, hex3("#0a0a0c"))
    rect(b, S, S, S - 70, 310, S - 64, 404, hex3("#0a0a0c"))
    draw_text(b, S, S, "CASH", 162, 329, 8, hex3("#ffffff"))
    p = out_dir / "atm_screen.png"
    write_png(p, S, S, b)
    paths["atm_screen"] = p

    # 8. Crisp illustrated $100 dollar bill
    b = canvas(S, S, hex3("#62c474"))
    rect(b, S, S, 24, 24, S - 24, S - 24, hex3("#7ed88c"))
    rect(b, S, S, 24, 24, S - 24, 36, hex3("#1c5929"))
    rect(b, S, S, 24, S - 36, S - 24, S - 24, hex3("#1c5929"))
    rect(b, S, S, 24, 24, 36, S - 24, hex3("#1c5929"))
    rect(b, S, S, S - 36, 24, S - 24, S - 24, hex3("#1c5929"))
    circle(b, S, S, S // 2, S // 2, 118, hex3("#479957"))
    draw_text(b, S, S, "$100", 142, 224, 9, hex3("#f4fff6"))
    p = out_dir / "dollar_bill.png"
    write_png(p, S, S, b)
    paths["dollar_bill"] = p

    # 9. Earth cutaway strata (exact Lockopia White House bollard cutaway look!)
    b = canvas(S, S, hex3("#8f6239"))
    rect(b, S, S, 0, 0, S, 96, hex3("#c9b086"))
    rect(b, S, S, 0, 96, S, 210, hex3("#a67647"))
    rect(b, S, S, 0, 210, S, 360, hex3("#855732"))
    rect(b, S, S, 0, 360, S, S, hex3("#633e22"))
    for y in (96, 210, 360):
        rect(b, S, S, 0, y, S, y + 6, hex3("#1b1612"))
    p = out_dir / "earth_strata.png"
    write_png(p, S, S, b)
    paths["earth_strata"] = p

    # 10. Reinforced concrete w/ faint aggregate dots
    b = canvas(S, S, hex3("#b4b8bf"))
    d1 = hex3("#8d929c")
    d2 = hex3("#cfd3d9")
    for k in range(120):
        cx = (k * 97 + 19) % S
        cy = (k * 151 + 43) % S
        circle(b, S, S, cx, cy, 4 if k % 3 else 6, d1 if k % 2 else d2)
    rect(b, S, S, 0, 0, S, 6, hex3("#2c2f36"))
    rect(b, S, S, 0, S - 6, S, S, hex3("#2c2f36"))
    p = out_dir / "concrete_slab.png"
    write_png(p, S, S, b)
    paths["concrete_slab"] = p

    # 11. Subtle crisp Lockopia asphalt road
    b = canvas(S, S, hex3("#4b5059"))
    sp = hex3("#3d424a")
    for k in range(180):
        circle(b, S, S, (k * 131 + 13) % S, (k * 73 + 29) % S, 3, sp)
    p = out_dir / "asphalt_road.png"
    write_png(p, S, S, b)
    paths["asphalt_road"] = p

    # 12. Crisp horizontal B&W burglar sweater stripes (for GLB Thief role!)
    b = canvas(S, S, hex3("#181c22"))
    wh = hex3("#f2f5fa")
    for row in range(8):
        y = row * 64
        rect(b, S, S, 0, y + 14, S, y + 40, wh)
    p = out_dir / "thief_stripes.png"
    write_png(p, S, S, b)
    paths["thief_stripes"] = p

    # 13. Orange hi-vis builder safety vest w/ silver reflective bands (for GLB Builder role!)
    b = canvas(S, S, hex3("#f47720"))
    sil = hex3("#e8eff7")
    dk = hex3("#2c313b")
    rect(b, S, S, 0, 175, S, 215, sil)
    rect(b, S, S, 0, 175, S, 180, dk)
    rect(b, S, S, 0, 210, S, 215, dk)
    rect(b, S, S, 0, 320, S, 360, sil)
    rect(b, S, S, 0, 320, S, 325, dk)
    rect(b, S, S, 0, 355, S, 360, dk)
    p = out_dir / "builder_vest.png"
    write_png(p, S, S, b)
    paths["builder_vest"] = p

    return paths


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "textures"
    res = generate_all(out)
    print(f"Generated {len(res)} crisp Lockopia textures in {out}")
