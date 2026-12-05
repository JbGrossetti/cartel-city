#!/usr/bin/env python3
"""
Compiles OpenRouter-generated black-on-white typography specimen PNGs into real,
installable vectorized TrueType (.ttf) and WOFF2 (.woff2) custom fonts using
Potrace + fontTools, including French accented capitals and punctuation.
"""

import os
import re
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ASSETS_FONTS = "/home/antigravity/cartel-city/assets/fonts"
PUBLIC_FONTS = "/home/antigravity/cartel-city/public/fonts"
PUBLIC_ART = "/home/antigravity/cartel-city/public/art"

UPM = 1000
CAP_HEIGHT = 760
ASCENT = 880
DESCENT = -180


def find_rows_and_glyphs(im_gray: Image.Image, thresh: int = 180):
    """Segment a clean black-on-white 4-row specimen image into row bounding boxes and glyph crops."""
    w, h = im_gray.size
    pix = im_gray.load()

    # Horizontal projection to find the 4 text rows (Title, A-M, N-Z, 0-9)
    row_has_ink = []
    for y in range(h):
        ink = 0
        for x in range(w):
            if pix[x, y] < thresh:
                ink += 1
        row_has_ink.append(ink > 6)

    rows = []
    in_row = False
    y0 = 0
    for y, has in enumerate(row_has_ink):
        if has and not in_row:
            in_row = True
            y0 = y
        elif not has and in_row:
            in_row = False
            if y - y0 > 20:
                rows.append((y0, y))
    if in_row and h - y0 > 20:
        rows.append((y0, h))

    return rows


def segment_row_into_n_glyphs(im_gray: Image.Image, y0: int, y1: int, expected_n: int, thresh: int = 180):
    """Segment a single horizontal text row into `expected_n` glyph x-intervals (handling stencil gaps!)."""
    w, _ = im_gray.size
    pix = im_gray.load()

    col_ink = []
    for x in range(w):
        cnt = 0
        for y in range(y0, y1):
            if pix[x, y] < thresh:
                cnt += 1
        col_ink.append(cnt > 0)

    # Extract raw connected ink runs
    runs = []
    in_run = False
    x0 = 0
    for x, has in enumerate(col_ink):
        if has and not in_run:
            in_run = True
            x0 = x
        elif not has and in_run:
            in_run = False
            if x - x0 >= 2:
                runs.append([x0, x])
    if in_run:
        runs.append([x0, w])

    # If more runs than expected_n (e.g. stencil gaps or detached serifs), merge smallest gaps iteratively!
    while len(runs) > expected_n:
        gaps = [(runs[i + 1][0] - runs[i][1], i) for i in range(len(runs) - 1)]
        _, best_i = min(gaps)
        runs[best_i][1] = runs[best_i + 1][1]
        runs.pop(best_i + 1)

    # If fewer runs than expected_n (two touching glyphs), split widest run at minimum-ink valley!
    while len(runs) < expected_n:
        widths = [(r[1] - r[0], i) for i, r in enumerate(runs)]
        _, best_i = max(widths)
        a, b = runs[best_i]
        # Find minimum vertical ink column in the middle 50%
        mid_a = a + (b - a) // 4
        mid_b = b - (b - a) // 4
        best_x = (a + b) // 2
        min_v = 10**9
        for x in range(mid_a, mid_b):
            v = sum(1 for y in range(y0, y1) if pix[x, y] < thresh)
            if v < min_v:
                min_v = v
                best_x = x
        runs[best_i:best_i + 1] = [[a, best_x], [best_x + 1, b]]

    # Tighten y-bounds per glyph with zero horizontal bleed from neighbor letters
    crops = []
    for a, b in runs:
        pad_y = 4
        crop = im_gray.crop((a, max(0, y0 - pad_y), b, min(im_gray.height, y1 + pad_y)))
        crops.append((crop, a, b, y0, y1))
    return crops


def trace_bitmap_to_svg_paths(crop_gray: Image.Image, thresh: int = 175):
    """Run potrace on a single glyph bitmap and return SVG path `d` strings + viewbox size."""
    # Upscale 2x for ultra-smooth potrace bezier curves
    bw = crop_gray.resize((crop_gray.width * 2, crop_gray.height * 2), Image.Resampling.BICUBIC)
    bw = bw.point(lambda p: 0 if p < thresh else 255, mode="1")

    with tempfile.NamedTemporaryFile(suffix=".pbm", delete=False) as fp:
        pbm_path = fp.name
        bw.save(pbm_path)
    svg_path = pbm_path + ".svg"
    try:
        subprocess.run(
            ["potrace", "-s", "--flat", "-a", "0.85", "-O", "0.2", "-t", "6", pbm_path, "-o", svg_path],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        svg_text = open(svg_path, "r", encoding="utf-8").read()
    finally:
        for p in (pbm_path, svg_path):
            if os.path.exists(p):
                os.remove(p)

    # Parse transform scale and path d strings from potrace SVG
    # Potrace outputs <g transform="translate(0.000000,H) scale(0.100000,-0.100000)">
    m_tr = re.search(r'translate\(([-\d.]+),([-\d.]+)\)\s*scale\(([-\d.]+),([-\d.]+)\)', svg_text)
    tx, ty, sx, sy = (0.0, float(bw.height), 0.1, -0.1)
    if m_tr:
        tx, ty, sx, sy = map(float, m_tr.groups())
    paths = re.findall(r'<path[^>]*\bd="([^"]+)"', svg_text)
    return paths, (bw.width, bw.height), (tx, ty, sx, sy)


def draw_potrace_paths_to_pen(paths, pen, tx, ty, sx, sy, scale, dx, dy):
    """Parse Potrace's M/m/l/c/z SVG commands and replay into a fontTools Cu2QuPen."""
    token_re = re.compile(r'[MmLlCcZz]|-?\d+(?:\.\d+)?')

    def to_font(px, py):
        # Potrace raw coords -> SVG coords (y-down) -> Font coords (y-up)
        x_svg = tx + px * sx
        y_svg = ty + py * sy  # 0 at top, h at bottom
        # Flip y so bottom of image is y=0
        return (x_svg * scale + dx, (ty - y_svg) * scale + dy)

    for d in paths:
        tokens = token_re.findall(d)
        i = 0
        cx, cy = 0.0, 0.0
        start_x, start_y = 0.0, 0.0
        cmd = None
        contour_open = False
        while i < len(tokens):
            tok = tokens[i]
            if tok.isalpha():
                cmd = tok
                i += 1
                if cmd in ('Z', 'z'):
                    if contour_open:
                        pen.closePath()
                        contour_open = False
                    cx, cy = start_x, start_y
                continue

            if cmd == 'M':
                if contour_open:
                    pen.closePath()
                cx, cy = float(tokens[i]), float(tokens[i + 1])
                i += 2
                start_x, start_y = cx, cy
                pen.moveTo(to_font(cx, cy))
                contour_open = True
                cmd = 'L'
            elif cmd == 'm':
                if contour_open:
                    pen.closePath()
                cx += float(tokens[i])
                cy += float(tokens[i + 1])
                i += 2
                start_x, start_y = cx, cy
                pen.moveTo(to_font(cx, cy))
                contour_open = True
                cmd = 'l'
            elif cmd == 'L':
                cx, cy = float(tokens[i]), float(tokens[i + 1])
                i += 2
                pen.lineTo(to_font(cx, cy))
            elif cmd == 'l':
                cx += float(tokens[i])
                cy += float(tokens[i + 1])
                i += 2
                pen.lineTo(to_font(cx, cy))
            elif cmd == 'C':
                x1, y1, x2, y2, x3, y3 = map(float, tokens[i:i + 6])
                i += 6
                pen.curveTo(to_font(x1, y1), to_font(x2, y2), to_font(x3, y3))
                cx, cy = x3, y3
            elif cmd == 'c':
                dx1, dy1, dx2, dy2, dx3, dy3 = map(float, tokens[i:i + 6])
                i += 6
                pen.curveTo(
                    to_font(cx + dx1, cy + dy1),
                    to_font(cx + dx2, cy + dy2),
                    to_font(cx + dx3, cy + dy3),
                )
                cx += dx3
                cy += dy3
            else:
                i += 1
        if contour_open:
            pen.closePath()


def make_rect_glyph(x0, y0, x1, y1):
    pen = TTGlyphPen(None)
    pen.moveTo((x0, y0))
    pen.lineTo((x0, y1))
    pen.lineTo((x1, y1))
    pen.lineTo((x1, y0))
    pen.closePath()
    return pen.glyph()


def make_poly_glyph(pts):
    pen = TTGlyphPen(None)
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()
    return pen.glyph()


def add_accent_to_glyph(base_glyph, base_adv, accent_type):
    """Build a crisp composite French accented glyph by adding a geometric acute/grave/circumflex/cedilla/diaeresis."""
    from fontTools.pens.recordingPen import RecordingPen

    # Copy base contours + add accent contour
    pen = TTGlyphPen(None)
    # Re-draw base glyph via draw() using empty glyf? TTGlyph has coordinates; easiest is draw with dummy glyf dict
    base_glyph.draw(pen, {})

    cx = base_adv // 2
    top = CAP_HEIGHT + 45

    def add_poly(pts):
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()

    if accent_type == "acute":
        add_poly([(cx - 45, top - 10), (cx + 75, top + 115), (cx + 105, top + 70), (cx - 10, top - 20)])
    elif accent_type == "grave":
        add_poly([(cx + 45, top - 10), (cx + 10, top - 20), (cx - 105, top + 70), (cx - 75, top + 115)])
    elif accent_type == "circumflex":
        add_poly([
            (cx - 100, top - 5), (cx, top + 105), (cx + 100, top - 5),
            (cx + 68, top - 30), (cx, top + 45), (cx - 68, top - 30),
        ])
    elif accent_type == "diaeresis":
        for ox in (-65, 65):
            add_poly([(cx + ox - 28, top), (cx + ox - 28, top + 62), (cx + ox + 28, top + 62), (cx + ox + 28, top)])
    elif accent_type == "cedilla":
        add_poly([(cx - 18, -10), (cx + 30, -10), (cx + 48, -95), (cx - 42, -130), (cx - 52, -88), (cx + 4, -72)])

    return pen.glyph()


def compile_specimen_to_font(specimen_path: str, family_name: str, out_slug: str):
    im_gray = Image.open(specimen_path).convert("L")
    rows = find_rows_and_glyphs(im_gray)
    print(f"[{family_name}] Detected {len(rows)} rows: {rows}")
    assert len(rows) >= 4, f"Expected 4 rows in {specimen_path}, got {len(rows)}"

    # Row 1: A-M (13), Row 2: N-Z (13), Row 3: 0-9 (10)
    row_specs = [
        (rows[1], "ABCDEFGHIJKLM"),
        (rows[2], "NOPQRSTUVWXYZ"),
        (rows[3], "0123456789"),
    ]

    glyph_map = {}
    metrics = {}

    # .notdef and space
    glyph_map[".notdef"] = make_rect_glyph(60, 0, 420, CAP_HEIGHT)
    metrics[".notdef"] = (480, 60)
    glyph_map["space"] = TTGlyphPen(None).glyph()
    metrics["space"] = (240, 0)

    for (ry0, ry1), chars in row_specs:
        crops = segment_row_into_n_glyphs(im_gray, ry0, ry1, len(chars))
        for ch, (crop, xa, xb, _, _) in zip(chars, crops):
            # Measure tight ink bounds inside crop BEFORE tracing
            cpix = crop.load()
            min_x, max_x, min_y, max_y = crop.width, 0, crop.height, 0
            for yy in range(crop.height):
                for xx in range(crop.width):
                    if cpix[xx, yy] < 175:
                        if xx < min_x: min_x = xx
                        if xx > max_x: max_x = xx
                        if yy < min_y: min_y = yy
                        if yy > max_y: max_y = yy
            if max_x <= min_x or max_y <= min_y:
                min_x, max_x, min_y, max_y = 0, crop.width - 1, 0, crop.height - 1

            # Tight-crop to ink with clean white margin so potrace never sees stray edge artifacts
            tight = Image.new("L", (max_x - min_x + 9, max_y - min_y + 9), 255)
            tight.paste(crop.crop((min_x, min_y, max_x + 1, max_y + 1)), (4, 4))
            ink_h_px = max_y - min_y + 1
            ink_w_px = max_x - min_x + 1

            paths, (bw_w, bw_h), (tx, ty, sx, sy) = trace_bitmap_to_svg_paths(tight)

            # Scale each glyph cleanly to exact CAP_HEIGHT (with Q's tail hanging below baseline)
            target_h = (CAP_HEIGHT + 65) if ch == "Q" else CAP_HEIGHT
            scale = target_h / (ink_h_px * 2.0)
            ink_w_units = ink_w_px * 2.0 * scale
            lsb = 34
            rsb = 34
            dx = lsb - (4 * 2.0 * scale)
            baseline_offset = -65 if ch == "Q" else 0
            dy = baseline_offset - (4 * 2.0 * scale)

            tt_pen = TTGlyphPen(None)
            q_pen = Cu2QuPen(tt_pen, max_err=1.5, reverse_direction=True)
            draw_potrace_paths_to_pen(paths, q_pen, tx, ty, sx, sy, scale, dx, dy)
            gname = f"uni{ord(ch):04X}"
            glyph_map[gname] = tt_pen.glyph()
            metrics[gname] = (int(round(ink_w_units + lsb + rsb)), lsb)

    # Punctuation & Symbols (clean geometric matching strokes)
    punct_defs = {
        ".": (make_rect_glyph(55, 0, 155, 100), 210),
        ",": (make_poly_glyph([(65, 100), (155, 100), (130, -85), (55, -85)]), 210),
        ":": (make_rect_glyph(55, 0, 155, 100), 210),
        "·": (make_rect_glyph(65, 320, 165, 420), 230),
        "-": (make_rect_glyph(45, 325, 295, 425), 340),
        "–": (make_rect_glyph(45, 330, 385, 420), 430),
        "—": (make_rect_glyph(45, 330, 495, 420), 540),
        "+": (make_poly_glyph([
            (170, 140), (260, 140), (260, 335), (410, 335), (410, 425), (260, 425),
            (260, 620), (170, 620), (170, 425), (20, 425), (20, 335), (170, 335),
        ]), 440),
        "/": (make_poly_glyph([(50, 0), (145, 0), (340, CAP_HEIGHT), (245, CAP_HEIGHT)]), 390),
        "!": (make_rect_glyph(70, 175, 175, CAP_HEIGHT), 245),
        "?": (make_rect_glyph(70, 175, 175, CAP_HEIGHT), 260),
        "'": (make_poly_glyph([(60, CAP_HEIGHT), (150, CAP_HEIGHT), (120, CAP_HEIGHT - 190), (65, CAP_HEIGHT - 190)]), 200),
        "’": (make_poly_glyph([(60, CAP_HEIGHT), (150, CAP_HEIGHT), (120, CAP_HEIGHT - 190), (65, CAP_HEIGHT - 190)]), 200),
        "(": (make_poly_glyph([(185, -40), (255, -40), (165, 360), (255, CAP_HEIGHT + 40), (185, CAP_HEIGHT + 40), (80, 360)]), 290),
        ")": (make_poly_glyph([(35, -40), (105, -40), (210, 360), (105, CAP_HEIGHT + 40), (35, CAP_HEIGHT + 40), (125, 360)]), 290),
        "★": (make_poly_glyph([
            (310, 740), (385, 510), (620, 510), (430, 370), (505, 140),
            (310, 280), (115, 140), (190, 370), (0, 510), (235, 510),
        ]), 640),
        "&": (make_rect_glyph(60, 0, 360, CAP_HEIGHT), 420),
    }
    # Better colon (two stacked dots) and exclamation (stem + dot)
    col_pen = TTGlyphPen(None)
    for y0, y1 in [(40, 145), (420, 525)]:
        col_pen.moveTo((55, y0)); col_pen.lineTo((55, y1)); col_pen.lineTo((155, y1)); col_pen.lineTo((155, y0)); col_pen.closePath()
    punct_defs[":"] = (col_pen.glyph(), 210)

    exc_pen = TTGlyphPen(None)
    for y0, y1 in [(0, 105), (185, CAP_HEIGHT)]:
        exc_pen.moveTo((70, y0)); exc_pen.lineTo((70, y1)); exc_pen.lineTo((175, y1)); exc_pen.lineTo((175, y0)); exc_pen.closePath()
    punct_defs["!"] = (exc_pen.glyph(), 245)

    for ch, (gl, adv) in punct_defs.items():
        gname = f"uni{ord(ch):04X}"
        glyph_map[gname] = gl
        metrics[gname] = (adv, 45)

    # French Accented Capitals!
    french_accents = {
        "É": ("E", "acute"),
        "È": ("E", "grave"),
        "Ê": ("E", "circumflex"),
        "Ë": ("E", "diaeresis"),
        "À": ("A", "grave"),
        "Â": ("A", "circumflex"),
        "Î": ("I", "circumflex"),
        "Ï": ("I", "diaeresis"),
        "Ô": ("O", "circumflex"),
        "Ù": ("U", "grave"),
        "Û": ("U", "circumflex"),
        "Ç": ("C", "cedilla"),
    }
    for accented, (base_ch, acc_type) in french_accents.items():
        base_name = f"uni{ord(base_ch):04X}"
        base_gl = glyph_map[base_name]
        base_adv, base_lsb = metrics[base_name]
        gname = f"uni{ord(accented):04X}"
        glyph_map[gname] = add_accent_to_glyph(base_gl, base_adv, acc_type)
        metrics[gname] = (base_adv, base_lsb)

    # Build cmap (map lowercase a-z and accented lowercase -> uppercase glyphs for seamless display rendering!)
    cmap = {32: "space"}
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
        gname = f"uni{ord(ch):04X}"
        cmap[ord(ch)] = gname
        if ch.isalpha():
            cmap[ord(ch.lower())] = gname
    for ch in punct_defs:
        cmap[ord(ch)] = f"uni{ord(ch):04X}"
    for ch in french_accents:
        gname = f"uni{ord(ch):04X}"
        cmap[ord(ch)] = gname
        cmap[ord(ch.lower())] = gname

    glyph_order = [".notdef", "space"] + [k for k in glyph_map if k not in (".notdef", "space")]

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyph_map)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT)
    fb.setupNameTable({
        "familyName": family_name,
        "styleName": "Regular",
        "uniqueFontIdentifier": f"{family_name}-1.0",
        "fullName": family_name,
        "psName": out_slug,
        "version": "Version 1.000",
    })
    fb.setupOS2(
        sTypoAscender=ASCENT,
        sTypoDescender=DESCENT,
        usWinAscent=ASCENT + 80,
        usWinDescent=abs(DESCENT),
        sxHeight=560,
        sCapHeight=CAP_HEIGHT,
    )
    fb.setupPost()

    ttf_path = os.path.join(ASSETS_FONTS, f"{out_slug}.ttf")
    woff2_path = os.path.join(PUBLIC_FONTS, f"{out_slug}.woff2")
    fb.save(ttf_path)

    tt = TTFont(ttf_path)
    tt.flavor = "woff2"
    tt.save(woff2_path)
    print(f"Compiled {ttf_path} ({os.path.getsize(ttf_path)//1024} KB) & {woff2_path} ({os.path.getsize(woff2_path)//1024} KB)")
    return ttf_path


def extract_deco_logo_png(specimen_path: str):
    """Extract the giant crisp 'CARTEL CITY' Miami Noir Deco wordmark as transparent gold & white PNGs."""
    im = Image.open(specimen_path).convert("L")
    rows = find_rows_and_glyphs(im)
    y0, y1 = rows[0]
    pad = 16
    crop = im.crop((0, max(0, y0 - pad), im.width, min(im.height, y1 + pad)))
    # Tighten left/right
    bbox = crop.point(lambda p: 255 if p < 185 else 0).getbbox()
    crop = crop.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(crop.width, bbox[2] + pad), min(crop.height, bbox[3] + pad)))

    # Upscale 2.5x cleanly via Potrace -> rasterize or smooth alpha mask!
    w2, h2 = crop.width * 2, crop.height * 2
    hi = crop.resize((w2, h2), Image.Resampling.LANCZOS)

    # Create White+Amber and Pure-Gold transparent wordmarks
    for name, col_left, col_right in [
        ("logo_cartel_city_white_amber.png", (248, 250, 252), (245, 158, 11)),
        ("logo_cartel_city_gold.png", (252, 211, 77), (245, 158, 11)),
    ]:
        rgba = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
        hpix = hi.load()
        rpix = rgba.load()
        # Split between CARTEL (left ~56%) and CITY (right ~44%)
        split_x = int(w2 * 0.585)
        for y in range(h2):
            for x in range(w2):
                v = hpix[x, y]
                alpha = max(0, min(255, int((235 - v) * 2.2)))
                if alpha > 0:
                    c = col_left if x < split_x else col_right
                    rpix[x, y] = (*c, alpha)
        out_p = os.path.join(PUBLIC_ART, name)
        rgba.save(out_p)
        print("Saved extracted Deco wordmark:", out_p, rgba.size)


def render_proof_sheet(razor_ttf: str, deco_ttf: str):
    """Render a visual proof sheet testing both compiled custom fonts + Space Grotesk on dark twilight background."""
    img = Image.new("RGB", (1400, 920), (10, 16, 30))
    d = ImageDraw.Draw(img)
    f_deco = ImageFont.truetype(deco_ttf, 108)
    f_razor_lg = ImageFont.truetype(razor_ttf, 68)
    f_razor_md = ImageFont.truetype(razor_ttf, 44)
    f_body = ImageFont.truetype(os.path.join(ASSETS_FONTS, "SpaceGrotesk-Medium.ttf"), 28)

    d.text((60, 45), "CARTEL CITY", font=f_deco, fill=(245, 158, 11))
    d.text((60, 190), "MIAMI NOIR DECO (COMPILED TTF):", font=f_body, fill=(148, 163, 184))
    d.text((60, 235), "ABCDEFGHIJKLM · 0123456789", font=ImageFont.truetype(deco_ttf, 52), fill=(244, 247, 252))

    d.line([(60, 330), (1340, 330)], fill=(52, 74, 115), width=2)
    d.text((60, 355), "NARCOS RAZOR SERIF (COMPILED TTF — EN + FR ACCENTS):", font=f_body, fill=(148, 163, 184))
    d.text((60, 405), "BRAQUAGE · ÉLECTIONS · ENLÈVEMENT", font=f_razor_lg, fill=(244, 247, 252))
    d.text((60, 505), "DÉPLACEMENT · CONTRÔLER UN BIG JACK ★★★", font=f_razor_md, fill=(252, 211, 77))
    d.text((60, 580), "ABCDEFGHIJKLMNOPQRSTUVWXYZ · 0123456789", font=f_razor_md, fill=(56, 189, 248))
    d.text((60, 650), "É È Ê Ë À Â Ç Ô Î Ï Ù Û · + - : ! ( ) /", font=f_razor_md, fill=(16, 185, 129))

    d.line([(60, 735), (1340, 735)], fill=(52, 74, 115), width=2)
    d.text((60, 760), "SPACE GROTESK BODY PAIRING:", font=f_body, fill=(148, 163, 184))
    d.text((60, 805), "Program your moves in silence. Share actions with your partner. Corrupt City Hall.", font=f_body, fill=(226, 232, 240))
    d.text((60, 850), "4 Pawns · 7 Weapons · 4 Corruption · 1 Weapon Token — Jump to 10 on BOTH tracks.", font=f_body, fill=(245, 158, 11))

    out = "/tmp/font_explore/compiled_font_proof.png"
    img.save(out)
    print("Saved compiled font proof:", out)


if __name__ == "__main__":
    os.makedirs(ASSETS_FONTS, exist_ok=True)
    os.makedirs(PUBLIC_FONTS, exist_ok=True)
    razor_ttf = compile_specimen_to_font(
        "/tmp/font_explore/dir_C_pulp_razor.png", "Cartel City Razor", "CartelCityRazor"
    )
    deco_ttf = compile_specimen_to_font(
        "/tmp/font_explore/dir_D_deco_inline.png", "Cartel City Deco", "CartelCityDeco"
    )
    extract_deco_logo_png("/tmp/font_explore/dir_D_deco_inline.png")
    render_proof_sheet(razor_ttf, deco_ttf)
