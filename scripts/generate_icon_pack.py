#!/usr/bin/env python3
"""
Generates a complete, stylistically unified 19-icon Cartel City tactical icon pack
via OpenRouter (google/gemini-3.1-flash-lite-image, ~$0.03 per icon) using the user's
existing armored vehicle pictogram as the visual style anchor!
Strips white backgrounds cleanly to transparent RGBA PNG (300 DPI print) + WebP (Lovable app).
"""

import base64
import concurrent.futures
import json
import os
import urllib.request
from PIL import Image, ImageDraw, ImageFont

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "google/gemini-3.1-flash-lite-image"

REF_VEHICLE = "/tmp/game_materials/samples/action_pictogram_vehicle.png"
ASSETS_ICONS = "/home/antigravity/cartel-city/assets/icons"
PUBLIC_ICONS = "/home/antigravity/cartel-city/public/icons"

STYLE_ANCHOR = (
    "Match the EXACT minimalist editorial pictogram illustration style of the attached reference armored vehicle icon: "
    "flat dark slate-charcoal (#2B333E) silhouette with subtle distressed screenprint speckles, crisp warm amber-gold (#F59E0B) highlights, "
    "and soft steel-blue (#94A3B8) accents, centered with generous padding on a PURE SOLID WHITE background (#FFFFFF). "
    "NO text, NO letters, NO numbers, NO border, NO circle frame, NO drop shadow — isolated crisp board-game icon only."
)

ICON_PROMPTS = {
    # 7 Action Icons
    "action_move": "Minimalist board-game icon of sleek running cartel getaway boots or directional tactical radar compass arrows, signaling rapid movement across a city.",
    "action_build": "Minimalist board-game icon of a modern industrial construction crane lifting a reinforced concrete building block.",
    "action_heist": "Minimalist board-game icon of a classical bank facade with a cracked armored vault door glowing amber inside.",
    "action_casino": "Minimalist board-game icon of a luxury poker spade stacked with high-roller casino chips and glowing amber accents.",
    "action_produce": "Minimalist board-game icon of a clandestine twin-chimney cartel industrial factory with warm amber lit windows and smoke puffs.",
    "action_sell": "Minimalist board-game icon of a sleek open aluminum briefcase overflowing with neat stacks of cash bills and amber gold accents.",
    "action_kidnap": "Minimalist board-game icon of a dark silhouette tied-up VIP target next to an amber padlock or handcuffs (clean, stylized board-game pictogram).",
    # 4 remaining Event Symbol Icons (vehicle uses the user's own reference!)
    "symbol_dynamite": "Minimalist board-game icon of a bundle of three dynamite sticks strapped with dark tape and a bright burning amber spark fuse.",
    "symbol_war": "Minimalist board-game icon of two crossed tactical assault rifles with a glowing amber crosshair center.",
    "symbol_elections": "Minimalist board-game icon of a sleek ballot box with a bright amber ballot paper sliding into the top slot.",
    "symbol_reroll": "Minimalist board-game icon of two fanned playing cards encircled by sleek opposing amber and slate refresh arrows.",
    # 3 Building Icons
    "bld_warehouse": "Minimalist board-game icon of a reinforced shipping-container cartel warehouse with wide corrugated garage bays and warm amber interior lights.",
    "bld_drug_lab": "Minimalist board-game icon of a clandestine chemistry Erlenmeyer flask and laboratory condenser tubes bubbling with glowing amber-gold liquid.",
    "bld_weapons_factory": "Minimalist board-game icon of an ammunition foundry anvil & heavy brass bullet cartridges stacked neatly.",
    # 4 Resource / Token Icons
    "tok_corruption": "Minimalist board-game icon of a heavy stamped gold-amber cartel coin embossed with a sleek dark crown/scale emblem.",
    "tok_drug": "Minimalist board-game icon of a neat brick package wrapped in dark tape with an amber stamp seal (stylized board game resource token).",
    "tok_weapon": "Minimalist board-game icon of a sleek matte-charcoal tactical submachine gun silhouette with amber sight accents.",
    "tok_hostage": "Minimalist board-game icon of a stylized VIP silhouette wearing a dark blindfold with a golden amber ransom tag.",
}


def encode_ref_data_uri(path: str) -> str:
    raw = open(path, "rb").read()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def strip_white_to_rgba(im: Image.Image) -> Image.Image:
    """Cleanly convert pure white background into smooth anti-aliased alpha transparency and trim + square-pad."""
    im = im.convert("RGBA")
    w, h = im.size
    pix = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            # Distance from white
            lum = (r + g + b) / 3.0
            sat = max(r, g, b) - min(r, g, b)
            if lum > 242 and sat < 18:
                pix[x, y] = (r, g, b, 0)
            elif lum > 218 and sat < 22:
                # Smooth edge anti-aliasing
                new_a = int(max(0, min(255, (242 - lum) / 24.0 * 255)))
                pix[x, y] = (r, g, b, new_a)

    # Crop to non-transparent content and re-center in crisp square 512x512 canvas
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    side = max(im.width, im.height)
    pad = int(side * 0.12)
    canvas = Image.new("RGBA", (side + pad * 2, side + pad * 2), (0, 0, 0, 0))
    canvas.paste(im, ((canvas.width - im.width) // 2, (canvas.height - im.height) // 2), im)
    return canvas.resize((512, 512), Image.Resampling.LANCZOS)


def generate_one(name: str, subject: str, ref_uri: str):
    out_png = os.path.join(ASSETS_ICONS, f"{name}.png")
    out_webp = os.path.join(PUBLIC_ICONS, f"{name}.webp")
    if os.path.exists(out_png) and os.path.exists(out_webp):
        return f"Cached {name}"

    payload = {
        "model": MODEL,
        "modalities": ["image", "text"],
        "image_config": {"aspect_ratio": "1:1"},
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"{subject} {STYLE_ANCHOR}"},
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
            "X-Title": "Cartel City Icon Studio",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    msg = data["choices"][0]["message"]
    images = msg.get("images", [])
    if not images:
        raise RuntimeError(f"No image returned for {name}")
    url = images[0].get("image_url", {}).get("url") or images[0].get("url", "")
    raw_bytes = base64.b64decode(url.split(",", 1)[1])

    raw_tmp = f"/tmp/icon_raw_{name}.png"
    with open(raw_tmp, "wb") as f:
        f.write(raw_bytes)
    clean_rgba = strip_white_to_rgba(Image.open(raw_tmp))
    clean_rgba.save(out_png, dpi=(300, 300))
    clean_rgba.resize((256, 256), Image.Resampling.LANCZOS).save(out_webp, "WEBP", quality=90)
    cost = data.get("usage", {}).get("cost", 0)
    return f"Generated {name} (${cost:.4f})"


def build_contact_sheet():
    names = ["symbol_vehicle"] + sorted(ICON_PROMPTS.keys())
    cols = 5
    rows = (len(names) + cols - 1) // cols
    cell = 240
    sheet = Image.new("RGB", (cols * cell, rows * cell), (16, 24, 42))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    for idx, nm in enumerate(names):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell, r * cell
        # Light pill plate so dark charcoal icons show cleanly just like on cards
        d.rounded_rectangle([x0 + 24, y0 + 16, x0 + cell - 24, y0 + cell - 46], radius=22, fill=(235, 240, 248))
        p = os.path.join(ASSETS_ICONS, f"{nm}.png")
        if os.path.exists(p):
            ic = Image.open(p).convert("RGBA").resize((156, 156), Image.Resampling.LANCZOS)
            sheet.paste(ic, (x0 + (cell - 156) // 2, y0 + 28), ic)
        tw = d.textlength(nm, font=f)
        d.text((x0 + (cell - tw) / 2, y0 + cell - 34), nm, font=f, fill=(252, 211, 77))
    out = "/tmp/font_explore/icon_pack_contact_sheet.png"
    sheet.save(out)
    print("Saved contact sheet:", out)


def main():
    os.makedirs(ASSETS_ICONS, exist_ok=True)
    os.makedirs(PUBLIC_ICONS, exist_ok=True)

    # First process the user's own armored vehicle icon as symbol_vehicle
    veh_rgba = strip_white_to_rgba(Image.open(REF_VEHICLE))
    veh_rgba.save(os.path.join(ASSETS_ICONS, "symbol_vehicle.png"), dpi=(300, 300))
    veh_rgba.resize((256, 256), Image.Resampling.LANCZOS).save(
        os.path.join(PUBLIC_ICONS, "symbol_vehicle.webp"), "WEBP", quality=90
    )
    print("Processed reference symbol_vehicle!")

    ref_uri = encode_ref_data_uri(REF_VEHICLE)

    # Generate all 18 remaining icons concurrently (6 workers -> finishes in ~25s!)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(generate_one, k, v, ref_uri): k for k, v in ICON_PROMPTS.items()}
        for fut in concurrent.futures.as_completed(futs):
            k = futs[fut]
            try:
                print(" ", fut.result())
            except Exception as e:
                print(f"  ERROR {k}: {e}")

    build_contact_sheet()


if __name__ == "__main__":
    main()
