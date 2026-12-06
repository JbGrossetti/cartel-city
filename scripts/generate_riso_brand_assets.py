#!/usr/bin/env python3
"""
Cartel City — Direction 1 (Risograph Heist Pop: Mucho Barcelona x Saul Bass) + Logo 2A
Generates via OpenRouter (google/gemini-3.1-flash-lite-image & flash-image):
  1. Ultra-crisp Master Logo 2A (Crown-A CARTEL CITY wordmark) -> transparent Ink Black, Risograph Overprint, & White/Gold PNGs
  2. Complete 19-icon Saul Bass Cut-Paper Risograph Icon Pack (512px transparent PNG + 256px WebP)
  3. 7 Bespoke Saul Bass Risograph Editorial Illustrations (Box Cover, 3 Roles, Bank, Casino, Chaos Event)
"""

import base64
import concurrent.futures
import json
import os
import urllib.request
from PIL import Image, ImageDraw, ImageFont

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_FAST = "google/gemini-3.1-flash-lite-image"
MODEL_HQ = "google/gemini-3.1-flash-image"

REF_DIR1 = "/tmp/brand_pitch/dir_1_risograph_heist.png"
REF_LOGO2A = "/tmp/brand_pitch/ref_logo_2a.png"

ASSETS_ICONS = "/home/antigravity/cartel-city/assets/icons_riso"
PUBLIC_ICONS = "/home/antigravity/cartel-city/public/icons"
ASSETS_ART = "/home/antigravity/cartel-city/assets/art_riso"
PUBLIC_ART = "/home/antigravity/cartel-city/public/art"

ICON_STYLE = (
    "Match the EXACT Saul Bass cut-paper Risograph icon style shown on the top-right of the attached reference moodboard: "
    "bold flat pitch-ink-black (#16161B) geometric cut-paper silhouette with deliberately misregistered Risograph overprint offset shadows "
    "in fluorescent coral-red (#F04E3E), electric cobalt blue (#1E5CE6), and mustard yellow (#F4C427), subtle grainy halftone riso texture, "
    "centered cleanly with generous padding on a PURE SOLID WHITE background (#FFFFFF). "
    "NO text, NO letters, NO numbers, NO circle frame, NO border — isolated iconic Saul Bass board-game pictogram only."
)

ICONS = {
    "action_move": "Saul Bass cut-paper icon of a sleek dynamic running gangster silhouette or bold getaway boots in mid-sprint.",
    "action_build": "Saul Bass cut-paper icon of a bold angular construction crane hoisting a geometric city block.",
    "action_heist": "Saul Bass cut-paper icon of an iconic square bank safe vault with a spoked dial wheel and keyhole.",
    "action_casino": "Saul Bass cut-paper icon of a bold poker spade layered with a classic notched casino chip.",
    "action_produce": "Saul Bass cut-paper icon of an angular twin-chimney factory puffing bold geometric smoke clouds.",
    "action_sell": "Saul Bass cut-paper icon of a sleek gangster briefcase bursting with bold geometric cash bills.",
    "action_kidnap": "Saul Bass cut-paper icon of classic bold linked handcuffs with a mischievous jagged surprise spark.",
    "symbol_dynamite": "Saul Bass cut-paper icon of a tilted stick/bundle of dynamite with a crackling star-burst fuse spark.",
    "symbol_vehicle": "Saul Bass cut-paper icon of a sleek mid-century boxy getaway car speeding sideways.",
    "symbol_war": "Saul Bass cut-paper icon of two bold crossed pistols/rifles forming an X with a jagged central burst.",
    "symbol_elections": "Saul Bass cut-paper icon of a bold angular ballot box with a sharp ballot card dropping into the slot.",
    "symbol_reroll": "Saul Bass cut-paper icon of two tilted overlapping playing cards encircled by bold opposing swap arrows.",
    "bld_warehouse": "Saul Bass cut-paper icon of an angular corrugated cartel warehouse with three wide loading bays.",
    "bld_drug_lab": "Saul Bass cut-paper icon of a bold triangular chemistry Erlenmeyer flask bubbling with geometric dots.",
    "bld_weapons_factory": "Saul Bass cut-paper icon of a bold industrial anvil with three sharp bullet silhouettes standing upright.",
    "tok_corruption": "Saul Bass cut-paper icon of a bold spiky royal crown stamped over a sleek coin.",
    "tok_drug": "Saul Bass cut-paper icon of a bold strapped contraband brick parcel with a diagonal tape seal.",
    "tok_weapon": "Saul Bass cut-paper icon of a bold stylized mid-century Tommy gun / submachine gun silhouette.",
    "tok_hostage": "Saul Bass cut-paper icon of a bold stylized VIP head silhouette wearing a sharp diagonal blindfold ribbon.",
}

ILLUS_STYLE = (
    "In the EXACT Saul Bass x Mucho Barcelona Risograph Heist Pop poster illustration style of the attached reference moodboard: "
    "warm archival cream paper background (#F4EFE1), bold flat cut-paper geometric characters and architecture in pitch ink-black (#16161B), "
    "fluorescent coral-red (#F04E3E), electric cobalt blue (#1E5CE6), mustard yellow (#F4C427), and riso teal (#149B7A), "
    "with authentic halftone dot shading, overprint multiply color overlaps, and playful, crazy, chaotic heist energy. "
    "ZERO text, ZERO words, ZERO letters anywhere in the image."
)

ILLUSTRATIONS = {
    "riso_cover_art": (
        "1:1",
        "Dynamic celebratory chaotic heist poster composition: stylized Saul Bass cut-paper gangsters running across diagonal geometric city rooftops, "
        "one holding a glowing crown, another carrying a bursting bank vault, getaway car zooming below, exploding cash bills and halftone starbursts. " + ILLUS_STYLE,
    ),
    "riso_role_mayor": (
        "3:4",
        "Playful Saul Bass Risograph poster portrait of a charismatic cheeky crooked Mayor wearing a sharp sash and tall crown-like hat, raising fists amid falling confetti and geometric City Hall pillars. " + ILLUS_STYLE,
    ),
    "riso_role_commissioner": (
        "3:4",
        "Playful Saul Bass Risograph poster portrait of a sly cartel Police Commissioner in aviator sunglasses holding a giant golden star badge while winking behind a dramatic spotlight beam. " + ILLUS_STYLE,
    ),
    "riso_role_godfather": (
        "3:4",
        "Playful Saul Bass Risograph poster portrait of a cool ruthless Cartel Godfather seated on an angular geometric throne stacked with golden coins, crowns, and city skyscrapers behind them. " + ILLUS_STYLE,
    ),
    "riso_bank_heist": (
        "4:3",
        "Witty Saul Bass Risograph illustration of two masked partners cracking open a giant crooked bank vault door together as golden coins and banknotes burst out in halftone rays. " + ILLUS_STYLE,
    ),
    "riso_casino_caper": (
        "4:3",
        "Witty Saul Bass Risograph illustration of giant tumbling dice, poker spades, roulette wheel, and stacked casino chips exploding playfully over a geometric skyline. " + ILLUS_STYLE,
    ),
    "riso_city_chaos": (
        "4:3",
        "Witty Saul Bass Risograph illustration of a crazy cartel city street with a speeding getaway car, bursting dynamite starburst, flying cash, and bold overlapping skyscrapers. " + ILLUS_STYLE,
    ),
    "riso_board_map": (
        "16:9",
        "Top-down flat architectural graphic poster map of a stylized playful cartel city in Saul Bass x Mucho Barcelona Risograph style: "
        "warm archival cream paper (#F4EFE1) with subtle geometric isometric street avenues, bold abstract city blocks, harbor water hints, "
        "soft halftone dot textures in muted coral, cobalt, and mustard yellow, kept airy and low-clutter so a board-game grid overlays cleanly on top. ZERO text, ZERO labels.",
    ),
}


def encode_uri(path: str) -> str:
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")


def call_openrouter(prompt: str, ref_uri: str, ratio: str, model: str) -> tuple[bytes, float]:
    payload = {
        "model": model,
        "modalities": ["image", "text"],
        "image_config": {"aspect_ratio": ratio},
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": ref_uri}},
                ],
            }
        ],
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {OPENROUTER_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/JbGrossetti/cartel-city",
            "X-Title": "Cartel City Risograph Studio",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=150) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    msg = data["choices"][0]["message"]
    images = msg.get("images", [])
    if not images:
        raise RuntimeError(f"No image returned: {str(msg)[:240]}")
    url = images[0].get("image_url", {}).get("url") or images[0].get("url", "")
    raw = base64.b64decode(url.split(",", 1)[1])
    cost = float(data.get("usage", {}).get("cost", 0) or 0)
    return raw, cost


def strip_white_keep_riso(im: Image.Image, out_size=512) -> Image.Image:
    """Cleanly remove pure white background while preserving vibrant Risograph coral/cobalt/yellow offset inks!"""
    im = im.convert("RGBA")
    w, h = im.size
    pix = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = pix[x, y]
            lum = (r + g + b) / 3.0
            sat = max(r, g, b) - min(r, g, b)
            if lum > 240 and sat < 20:
                pix[x, y] = (r, g, b, 0)
            elif lum > 218 and sat < 22:
                na = int(max(0, min(255, (240 - lum) / 22.0 * 255)))
                pix[x, y] = (r, g, b, na)
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    side = max(im.width, im.height)
    pad = int(side * 0.10)
    canvas = Image.new("RGBA", (side + pad * 2, side + pad * 2), (0, 0, 0, 0))
    canvas.paste(im, ((canvas.width - im.width) // 2, (canvas.height - im.height) // 2), im)
    return canvas.resize((out_size, out_size), Image.Resampling.LANCZOS)


def generate_master_logo_2a():
    """Generate an ultra-crisp 16:9 high-res master of Logo 2A (Crown-A CARTEL CITY) and export 3 transparent colorways."""
    ref_uri = encode_uri(REF_LOGO2A)
    prompt = (
        "Recreate this EXACT 'CARTEL CITY' stacked wordmark logo (where the letter A in CARTEL is ingeniously formed by a sharp bold geometric crown) "
        "as an ultra-crisp, razor-sharp, giant flat vector master in pure solid pitch black (#000000) centered on a PURE SOLID WHITE background (#FFFFFF). "
        "Preserve the exact bold modernist geometric letterforms, spacing, and crown-shaped A from the attached reference. "
        "Zero gradients, zero shadows, zero texture, zero extra elements — pure clean brand logo master."
    )
    raw, cost = call_openrouter(prompt, ref_uri, "16:9", MODEL_HQ)
    raw_p = "/tmp/brand_pitch/logo_2a_master_raw.png"
    with open(raw_p, "wb") as f:
        f.write(raw)

    gray = Image.open(raw_p).convert("L")
    bbox = gray.point(lambda p: 255 if p < 185 else 0).getbbox()
    pad = 18
    crop = gray.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(gray.width, bbox[2] + pad), min(gray.height, bbox[3] + pad)))
    # Upscale 2x cleanly for 300 DPI box cover sharpness
    w2, h2 = crop.width * 2, crop.height * 2
    hi = crop.resize((w2, h2), Image.Resampling.LANCZOS)
    hpix = hi.load()

    def make_tinted(rgb):
        out = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
        op = out.load()
        for y in range(h2):
            for x in range(w2):
                a = max(0, min(255, int((230 - hpix[x, y]) * 2.4)))
                if a > 0:
                    op[x, y] = (*rgb, a)
        return out

    # 1. Pure Ink Black (for warm cream paper!)
    ink = make_tinted((22, 22, 27))
    ink.save(os.path.join(ASSETS_ART, "logo_2a_ink.png"), dpi=(300, 300))
    ink.resize((900, int(900 * h2 / w2)), Image.Resampling.LANCZOS).save(
        os.path.join(PUBLIC_ART, "logo_2a_ink.png")
    )

    # 2. Risograph Overprint Signature (Coral + Cobalt offset shadow behind Ink Black!)
    riso = Image.new("RGBA", (w2 + 24, h2 + 24), (0, 0, 0, 0))
    coral = make_tinted((240, 78, 62))
    cobalt = make_tinted((30, 92, 230))
    riso.alpha_composite(cobalt, (18, 16))
    riso.alpha_composite(coral, (9, 8))
    riso.alpha_composite(ink, (0, 0))
    riso.save(os.path.join(ASSETS_ART, "logo_2a_riso.png"), dpi=(300, 300))
    riso.resize((900, int(900 * riso.height / riso.width)), Image.Resampling.LANCZOS).save(
        os.path.join(PUBLIC_ART, "logo_2a_riso.png")
    )

    # 3. Cream / Gold (for bold dark/coral headers)
    cream = make_tinted((244, 239, 225))
    cream.save(os.path.join(ASSETS_ART, "logo_2a_cream.png"), dpi=(300, 300))
    cream.resize((900, int(900 * h2 / w2)), Image.Resampling.LANCZOS).save(
        os.path.join(PUBLIC_ART, "logo_2a_cream.png")
    )
    print(f"Master Logo 2A generated (${cost:.4f}) -> {w2}x{h2}px (ink, riso, cream)")


def main():
    os.makedirs(ASSETS_ICONS, exist_ok=True)
    os.makedirs(PUBLIC_ICONS, exist_ok=True)
    os.makedirs(ASSETS_ART, exist_ok=True)
    os.makedirs(PUBLIC_ART, exist_ok=True)

    ref_dir1_uri = encode_uri(REF_DIR1)

    # 1. Master Logo 2A
    generate_master_logo_2a()

    # 2. All 19 Saul Bass Risograph Icons concurrently
    def gen_icon(item):
        name, subj = item
        raw, cost = call_openrouter(f"{subj} {ICON_STYLE}", ref_dir1_uri, "1:1", MODEL_FAST)
        raw_p = f"/tmp/brand_pitch/raw_ic_{name}.png"
        with open(raw_p, "wb") as f:
            f.write(raw)
        clean = strip_white_keep_riso(Image.open(raw_p), 512)
        clean.save(os.path.join(ASSETS_ICONS, f"{name}.png"), dpi=(300, 300))
        clean.resize((256, 256), Image.Resampling.LANCZOS).save(
            os.path.join(PUBLIC_ICONS, f"{name}.webp"), "WEBP", quality=92
        )
        return f"icon {name} (${cost:.4f})"

    # 3. All 8 Saul Bass Risograph Illustrations concurrently
    def gen_illus(item):
        name, (ratio, pr) = item
        raw, cost = call_openrouter(pr, ref_dir1_uri, ratio, MODEL_HQ)
        png_p = os.path.join(ASSETS_ART, f"{name}.png")
        with open(png_p, "wb") as f:
            f.write(raw)
        im = Image.open(png_p).convert("RGB")
        im.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
        im.save(os.path.join(PUBLIC_ART, f"{name}.webp"), "WEBP", quality=88)
        return f"illus {name} (${cost:.4f})"

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(gen_icon, it) for it in ICONS.items()] + [
            ex.submit(gen_illus, it) for it in ILLUSTRATIONS.items()
        ]
        for fut in concurrent.futures.as_completed(futs):
            try:
                print("  OK:", fut.result())
            except Exception as e:
                print("  ERR:", e)

    # Build a crisp contact sheet of all 19 Risograph icons on warm cream paper
    names = sorted(ICONS.keys())
    cols, cell = 5, 220
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), (244, 239, 225))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("/home/antigravity/cartel-city/assets/fonts/SpaceGrotesk-Bold.ttf", 16)
    for idx, nm in enumerate(names):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell, r * cell
        d.rounded_rectangle([x0 + 16, y0 + 12, x0 + cell - 16, y0 + cell - 42], radius=14, fill=(255, 253, 247), outline=(22, 22, 27), width=3)
        ic = Image.open(os.path.join(ASSETS_ICONS, f"{nm}.png")).convert("RGBA").resize((142, 142), Image.Resampling.LANCZOS)
        sheet.paste(ic, (x0 + (cell - 142) // 2, y0 + 22), ic)
        tw = d.textlength(nm, font=f)
        d.text((x0 + (cell - tw) / 2, y0 + cell - 32), nm, font=f, fill=(22, 22, 27))
    sheet.save("/tmp/brand_pitch/riso_icons_contact_sheet.png")
    print("Saved Risograph 19-icon contact sheet!")


if __name__ == "__main__":
    main()
