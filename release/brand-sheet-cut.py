"""Cut a green-screen brand sheet into AdForge's checklist pictures (names like fizzco-assets)."""
import json
import os
import sys
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
PRODUCT = sys.argv[3] if len(sys.argv) > 3 else "ball"
PLAN_FILE = sys.argv[4] if len(sys.argv) > 4 else None  # a sheet laid out differently (see plan files)  # the last square in row 3: ball, gift_box, drink_bottle...
OUT.mkdir(parents=True, exist_ok=True)
im = Image.open(SRC).convert("RGB")
W, H = im.size
px = im.load()


def greenness(p):
    r, g, b = p
    return g - max(r, b)


LOOSE = os.environ.get("SHEET_KEY") == "loose"  # for a sheet whose generator put a light green glow round each item


def keyish(p):  # the screen itself, (0-60, 220+, 0-60): green items (balloon, slime) are never this pure
    if LOOSE:
        return p[1] > 190 and p[1] - max(p[0], p[2]) > 110
    return p[1] > 220 and p[0] < 70 and p[2] < 70


# 1. background = the green connected to the border (green inside an item stays)
bg = bytearray(W * H)
q = deque((x, y) for x in range(W) for y in (0, H - 1)) + deque((x, y) for y in range(H) for x in (0, W - 1))
while q:
    x, y = q.popleft()
    i = y * W + x
    if bg[i] or not keyish(px[x, y]):
        continue
    bg[i] = 1
    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= nx < W and 0 <= ny < H and not bg[ny * W + nx]:
            q.append((nx, ny))

# enclosed holes of pure screen green (inside a ring) are background too; green items are never this pure
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]
        if g > 225 and r < 50 and b < 50:
            bg[y * W + x] = 1

# 2. items = connected pieces of everything else
seen = bytearray(W * H)
boxes = []
for y0 in range(H):
    for x0 in range(W):
        i0 = y0 * W + x0
        if bg[i0] or seen[i0]:
            continue
        seen[i0] = 1
        q = deque([(x0, y0)])
        n, x1, y1, x2, y2 = 0, x0, y0, x0, y0
        while q:
            x, y = q.popleft()
            n += 1
            x1, y1, x2, y2 = min(x1, x), min(y1, y), max(x2, x), max(y2, y)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H:
                        j = ny * W + nx
                        if not bg[j] and not seen[j]:
                            seen[j] = 1
                            q.append((nx, ny))
        boxes.append([x1, y1, x2 + 1, y2 + 1, n])

# drop specks; fold small pieces into the item whose box (grown a little) holds them
big = [b for b in boxes if b[4] >= 1500]
for b in boxes:
    if b[4] < 1500 and b[4] >= 30:
        for t in big:
            if t[0] - 12 <= b[0] and b[2] <= t[2] + 12 and t[1] - 12 <= b[1] and b[3] <= t[3] + 12:
                t[0], t[1], t[2], t[3] = min(t[0], b[0]), min(t[1], b[1]), max(t[2], b[2]), max(t[3], b[3])
                break

# 3. rows, then left to right
big.sort(key=lambda b: (b[1] + b[3]) / 2)
rows, cur, bottom = [], [], -1
for b in big:
    if cur and (b[1] + b[3]) / 2 > bottom:
        rows.append(cur)
        cur = []
    cur.append(b)
    bottom = max(bottom, b[3]) if len(cur) > 1 else b[3]
rows.append(cur)
rows = [sorted(r, key=lambda b: b[0]) for r in rows]


def join(row):
    """In one row, pieces that overlap side to side are one item (the letters of a logo)."""
    out = []
    for b in row:
        if out and b[0] < out[-1][2]:
            a = out[-1]
            a[0], a[1], a[2], a[3], a[4] = min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]), a[4] + b[4]
        else:
            out.append(list(b))
    return out


rows = [join(r) for r in rows]
CUSTOM = json.load(open(PLAN_FILE)) if PLAN_FILE else None


def split(b, parts):
    """Cut a box holding `parts` items side by side at the emptiest columns between them."""
    x1, y1, x2, y2 = b[:4]
    counts = [sum(1 for y in range(y1, y2) if not bg[y * W + x]) for x in range(x1, x2)]
    cuts, margin = [], 25
    for c in sorted(range(margin, len(counts) - margin), key=lambda i: counts[i]):
        if all(abs(c - k) > margin for k in cuts):
            cuts.append(c)
        if len(cuts) == parts - 1:
            break
    edges = [x1] + [x1 + c for c in sorted(cuts)] + [x2]
    out = []
    for a, z in zip(edges, edges[1:]):
        ys = [y for y in range(y1, y2) if any(not bg[y * W + x] for x in range(a, z, 2))]
        out.append([a, min(ys), z, max(ys) + 1, 0])
    return out


if CUSTOM:
    for key, parts in sorted(CUSTOM.get("split", {}).items(), key=lambda kv: [-int(n) for n in kv[0].split(",")]):
        r, i = map(int, key.split(","))
        rows[r][i:i + 1] = split(rows[r][i], parts)
print("rows:", [len(r) for r in rows])
for r in rows:
    print("  ", [(b[0], b[1], b[2] - b[0], b[3] - b[1]) for b in r])

# what each row holds: (name, size, mode); mode fit = keep proportions on transparent, fill = rectangle edge to edge
SQ, BRICK, BAR, WIDE, POSTER = (256, 256), (384, 128), (512, 128), (1024, 256), (768, 512)
PLAN = [
    [("balloon-blue", SQ, "fit"), ("balloon-green", SQ, "fit"), ("balloon-red", SQ, "fit"), ("balloon-yellow", SQ, "fit")],
    [("lantern-gold", SQ, "fit"), ("lantern-red", SQ, "fit"), ("lantern-teal", SQ, "fit"), ("lantern-violet", SQ, "fit")],
    [("coin", SQ, "fit"), ("star", SQ, "fit"), ("crown", SQ, "fit"), ("gem", SQ, "fit"), ("mascot", SQ, "fit"), (PRODUCT, SQ, "fit")],
    [("brick-blue", BRICK, "fill"), ("brick-green", BRICK, "fill"), ("brick-purple", BRICK, "fill"), ("brick-red", BRICK, "fill")],
    [("brick-orange", BRICK, "fill"), ("brick-sky", BRICK, "fill"), ("brick-bonus", BRICK, "fill"), ("brick-stone", BRICK, "fill")],
    [("paddle-standard", BAR, "fit"), ("paddle-wide", BAR, "fit"), ("paddle-sticky", BAR, "fit"), ("paddle-cannon", BAR, "fit"),
     ("paddle-wood", BAR, "fit")],
    [("block-coral", BAR, "fill"), ("block-teal", BAR, "fill"), ("block-yellow", BAR, "fill"), ("sign_plate", BAR, "fill")],
    [("banner", WIDE, "crop"), ("floor_logo", WIDE, "fit")],
    [("poster", POSTER, "frame")],
]
SIZES = {"SQ": SQ, "BRICK": BRICK, "BAR": BAR, "WIDE": WIDE, "POSTER": POSTER}
if CUSTOM:
    PLAN = [[(it[0], SIZES[it[1]], it[2]) if it else None for it in row] for row in CUSTOM["rows"]]
    print("rows after splits:", [len(r) for r in rows])
if [len(r) for r in rows] != [len(p) for p in PLAN]:
    sys.exit("the sheet's layout doesn't match the expected rows")


def cutout(b, inset=0):
    """The item's box with the green made transparent and green fringes cleaned."""
    x1, y1, x2, y2 = b[0] + inset, b[1] + inset, b[2] - inset, b[3] - inset
    out = Image.new("RGBA", (x2 - x1, y2 - y1))
    o = out.load()
    for y in range(y1, y2):
        for x in range(x1, x2):
            r, g, bl = px[x, y]
            if bg[y * W + x]:
                o[x - x1, y - y1] = (r, min(g, max(r, bl)), bl, 0)
                continue
            near = any(bg[ny * W + nx] for nx in range(x - 3, x + 4) for ny in range(y - 3, y + 4) if 0 <= nx < W and 0 <= ny < H)
            a = 255
            if near and greenness((r, g, bl)) > 12:  # an edge pixel mixed with the green screen
                a = max(0, min(255, int(255 * (1 - (greenness((r, g, bl)) - 12) / 140))))
                g = max(r, bl)
            o[x - x1, y - y1] = (r, g, bl, a)
    return out


def fit(piece, size, margin):
    w, h = size[0] - 2 * margin, size[1] - 2 * margin
    s = min(w / piece.width, h / piece.height)
    p = piece.resize((round(piece.width * s), round(piece.height * s)), Image.LANCZOS)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(p, ((size[0] - p.width) // 2, (size[1] - p.height) // 2))
    return canvas


def crop_to(piece, size, left=None):
    """The largest window of the right proportions, centred on the item (or from `left` across)."""
    want = size[0] / size[1]
    w, h = piece.size
    if w / h > want:
        nw = round(h * want)
        x = (w - nw) // 2 if left is None else min(left, w - nw)
        piece = piece.crop((x, 0, x + nw, h))
    else:
        nh = round(w / want)
        y = (h - nh) // 2
        piece = piece.crop((0, y, w, y + nh))
    return piece.resize(size, Image.LANCZOS)


for row, plan in zip(rows, PLAN):
    for b, item in zip(row, plan):
        if item is None:
            continue
        name, size, mode = item
        if mode == "fit":
            pic = fit(cutout(b), size, 6 if size == SQ else 4)
        elif mode == "fill":
            pic = cutout(b, inset=2).resize(size, Image.LANCZOS)
        elif mode == "crop":
            pic = crop_to(cutout(b, inset=2), size, left=80)
        elif mode == "cropc":
            pic = crop_to(cutout(b, inset=2), size)
        else:  # "frame": the whole picture, too wide for the type, on a blurred copy of itself so nothing is cut off
            piece = cutout(b, inset=2)
            back = crop_to(piece, size).filter(ImageFilter.GaussianBlur(18))
            s_ = size[0] / piece.width
            front = piece.resize((size[0], round(piece.height * s_)), Image.LANCZOS)
            back.alpha_composite(front, (0, (size[1] - front.height) // 2))
            pic = back
        pic.save(OUT / f"{name}.png", optimize=True)
        print(f"{name}.png {size[0]}x{size[1]} from {b[2] - b[0]}x{b[3] - b[1]} ({mode})")


# rectangle types are solid to the edges: soft or see-through edge pixels take the colour just inside
RECT = ("brick", "block", "sign_plate", "banner", "poster")
for f in OUT.glob("*.png"):
    if f.stem.split("-")[0] not in RECT:
        continue
    im = Image.open(f).convert("RGBA"); p_ = im.load(); w, h = im.size; m = 10
    for y in range(h):
        for x in range(w):
            if p_[x, y][3] < 250:
                p_[x, y] = p_[min(max(x, m), w - 1 - m), min(max(y, m), h - 1 - m)][:3] + (255,)
    im.convert("RGB").save(f, optimize=True)

# the floor logo has no green of its own: any green tint left on it is the screen
f = OUT / "floor_logo.png"
if f.exists():
    im = Image.open(f).convert("RGBA"); p_ = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p_[x, y]
            gn = g - max(r, b)
            if a and gn > 8:
                p_[x, y] = (r, max(r, b), b, 0 if gn > 60 else int(a * (1 - (gn - 8) / 52)))
    im.save(f, optimize=True)
print("done:", len(list(OUT.glob("*.png"))), "pictures")
