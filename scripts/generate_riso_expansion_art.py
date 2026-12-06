#!/usr/bin/env python3
"""
Cartel City — Expansion Bespoke Risograph Illustrations & Tabletop Icons (Direction 1: Mucho Barcelona x Saul Bass)
Generates:
  - 6 bespoke Event Card illustrations (1 unique art piece per Event card)
  - 6 bespoke Objective Card illustrations (so all 14 Objective cards have unique, unmistakable stories)
  - 2 epic Tier-3 Venue Banner illustrations (Big Bank & Big Jack)
  - 2 new Saul Bass Risograph icons: bld_residence (Board Corner Mansion) & tok_pizza (First-Player Token!)
"""

import base64
import concurrent.futures
import json
import os
import urllib.request
from PIL import Image, ImageDraw

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_FAST = "google/gemini-3.1-flash-lite-image"
MODEL_HQ = "google/gemini-3.1-flash-image"

ASSETS_ART = "/home/antigravity/cartel-city/assets/art_riso"
PUBLIC_ART = "/home/antigravity/cartel-city/public/art"
ASSETS_ICONS = "/home/antigravity/cartel-city/assets/icons_riso"
PUBLIC_ICONS = "/home/antigravity/cartel-city/public/icons"

REF_ILLUS = os.path.join(ASSETS_ART, "riso_cover_art.png")
REF_ICON = os.path.join(ASSETS_ICONS, "bld_warehouse.png")

ILLUS_STYLE = (
    "Match the EXACT Saul Bass x Mucho Barcelona Risograph Heist Pop poster illustration style of the attached reference image: "
    "warm archival cream paper background (#F4EFE1), bold flat cut-paper geometric characters and architecture in pitch ink-black (#16161B), "
    "fluorescent coral-red (#F04E3E), electric cobalt blue (#1E5CE6), mustard yellow (#F4C427), and riso teal (#149B7A), "
    "with authentic halftone dot shading, overprint multiply color overlaps, and playful, crazy, chaotic heist energy. "
    "ZERO text, ZERO words, ZERO letters, ZERO numbers anywhere in the image."
)

ICON_STYLE = (
    "Match the EXACT Saul Bass cut-paper Risograph icon style of the attached reference icon: "
    "bold flat pitch-ink-black (#16161B) geometric cut-paper silhouette with deliberately misregistered Risograph overprint offset shadows "
    "in fluorescent coral-red (#F04E3E), electric cobalt blue (#1E5CE6), and mustard yellow (#F4C427), subtle grainy halftone riso texture, "
    "centered cleanly with generous padding on a PURE SOLID WHITE background (#FFFFFF). "
    "NO text, NO letters, NO numbers, NO circle frame, NO border — isolated iconic Saul Bass board-game pictogram only."
)

NEW_ILLUS = {
    # 6 Unique Event Card Illustrations
    "riso_evt_economic_crisis": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a chaotic economic crash: bold red jagged downward stock-market zigzag arrow crashing through geometric skyscrapers while comic silhouetted gangsters in fedoras pour out onto the streets multiplying in excitement with flying banknotes. " + ILLUS_STYLE,
    ),
    "riso_evt_construction_boom": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a wild city construction boom: three giant yellow and coral geometric tower cranes hoisting colorful cut-paper factories and warehouses into the sky while blueprints and confetti flutter overhead. " + ILLUS_STYLE,
    ),
    "riso_evt_negotiation": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a cheeky shady cartel negotiation: two stylized silhouetted hands in sharp suit sleeves shaking across a diagonal poker table while fanned blank playing cards, envelopes, and yellow stars burst upward between them. " + ILLUS_STYLE,
    ),
    "riso_evt_season_change": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a giant geometric spinning wheel of four seasons (sun, falling leaves, raindrop clouds, blossoms) rotating dramatically over a colorful cut-paper cartel city skyline with swirling wind ribbons. " + ILLUS_STYLE,
    ),
    "riso_evt_weekend": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a crazy weekend street chase: three sleek boxy mid-century getaway cars zooming in different directions across an intersection with dramatic coral and cobalt speed-lines, tire smoke puffs, and cheering gangsters leaning out windows. " + ILLUS_STYLE,
    ),
    "riso_evt_snap_elections": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of wild surprise snap elections: an oversized dramatic cobalt ballot box bursting open with megaphones, flying blank ballot slips, starburst confetti, and tiny silhouetted rivals scrambling up City Hall steps. " + ILLUS_STYLE,
    ),
    # 6 Unique Objective Card Illustrations
    "riso_obj_hostages": (
        "4:3",
        "Playful comic Saul Bass Risograph poster illustration of a lighthearted cartoon heist hideout: three quirky geometric VIP silhouettes wearing stylish blindfolds and oversized bow-ties sitting politely on stacked suitcases surrounded by yellow crowns and comic sparkles. " + ILLUS_STYLE,
    ),
    "riso_obj_drug_stash": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a massive secret cobalt cartel chemistry vault: towering shelves packed with glowing cobalt Erlenmeyer flasks, geometric strapped crates, and rising halftone bubbles inside an angular warehouse. " + ILLUS_STYLE,
    ),
    "riso_obj_armory": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a dramatic comic secret armory: open steel vault doors revealing stacked coral-red and black geometric supply crates, stylized retro comic laser/tommy-gun silhouettes, and a glowing mustard spotlight beam. " + ILLUS_STYLE,
    ),
    "riso_obj_supply_chain": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of an unstoppable cartel logistics empire: interlocking circular geometric arrows connecting a teal warehouse, a speeding delivery van, a cargo ship, and a factory chimney in bold Mucho Barcelona poster style. " + ILLUS_STYLE,
    ),
    "riso_obj_narco_kingpin": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a legendary Narco Kingpin: a bold black silhouetted boss wearing a fedora and giant jagged mustard crown towering victoriously over electric cobalt laboratory towers and city spotlights. " + ILLUS_STYLE,
    ),
    "riso_obj_warlord": (
        "4:3",
        "Playful Saul Bass Risograph poster illustration of a fearless Syndicate Warlord: a dramatic cut-paper boss standing tall atop coral-red fortress skyscrapers with sweeping yellow searchlights, jagged starbursts, and crossed banners behind them. " + ILLUS_STYLE,
    ),
    # 2 Epic Tier-3 Venue Banner Illustrations
    "riso_venue_big_bank": (
        "16:9",
        "Wide dramatic Saul Bass Risograph graphic banner of a monumental fortress Federal Reserve Big Bank: towering classical marble columns in coral and ink black framing a gigantic spoked circular golden vault door radiating halftone burst lines and flying cash bills. " + ILLUS_STYLE,
    ),
    "riso_venue_big_jack": (
        "16:9",
        "Wide dramatic Saul Bass Risograph graphic banner of an extravagant Big Jack luxury mega-casino: dazzling geometric neon palace silhouette in electric cobalt and mustard yellow crowned by a giant spade emblem, spinning roulette wheel, and tumbling dice starbursts. " + ILLUS_STYLE,
    ),
}

NEW_ICONS = {
    "bld_residence": "Saul Bass cut-paper icon of a sleek stylized mid-century luxury hilltop villa mansion with a bold pitched roof and two tiny palm-tree silhouettes.",
    "tok_pizza": "Saul Bass cut-paper icon of a playful bold triangular pizza slice with geometric pepperoni circles and a cheeky starburst spark (used as a board game first-player token).",
}


def encode_uri(path: str) -> str:
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")


def call_openrouter(prompt: str, ref_uri: str, ratio: str, model: str) -> bytes:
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
            "X-Title": "Cartel City Risograph Expansion Art",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    msg = data["choices"][0]["message"]
    imgs = msg.get("images") or []
    if not imgs:
        raise RuntimeError(f"No image returned: {str(data)[:300]}")
    url = imgs[0]["image_url"]["url"]
    return base64.b64decode(url.split(",", 1)[1])


def extract_clean_rgba_icon(raw_bytes: bytes, out_512: str, out_256: str):
    tmp = out_512 + ".tmp.png"
    with open(tmp, "wb") as f:
        f.write(raw_bytes)
    im = Image.open(tmp).convert("RGBA")
    os.remove(tmp)
    px = im.load()
    w, h = im.size
    # Flood-fill background white -> transparent
    visited = [[False] * w for _ in range(h)]
    stack = []
    for x in range(w):
        stack.append((x, 0))
        stack.append((x, h - 1))
    for y in range(h):
        stack.append((0, y))
        stack.append((w - 1, y))
    while stack:
        x, y = stack.pop()
        if x < 0 or x >= w or y < 0 or y >= h or visited[y][x]:
            continue
        r, g, b, a = px[x, y]
        if r > 232 and g > 232 and b > 232:
            visited[y][x] = True
            px[x, y] = (255, 255, 255, 0)
            stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    # Soft feather near-white edge pixels adjacent to transparency
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = px[x, y]
            if a > 0 and r > 225 and g > 225 and b > 225:
                if (
                    px[x - 1, y][3] == 0
                    or px[x + 1, y][3] == 0
                    or px[x, y - 1][3] == 0
                    or px[x, y + 1][3] == 0
                ):
                    px[x, y] = (r, g, b, 60)

    bbox = im.getbbox()
    if bbox:
        cropped = im.crop(bbox)
    else:
        cropped = im
    side = max(cropped.width, cropped.height)
    pad = int(side * 0.10)
    canvas = Image.new("RGBA", (side + pad * 2, side + pad * 2), (0, 0, 0, 0))
    canvas.paste(
        cropped,
        ((canvas.width - cropped.width) // 2, (canvas.height - cropped.height) // 2),
        cropped,
    )
    canvas.resize((512, 512), Image.Resampling.LANCZOS).save(out_512, optimize=True)
    canvas.resize((256, 256), Image.Resampling.LANCZOS).save(out_256, optimize=True)


def main():
    os.makedirs(ASSETS_ART, exist_ok=True)
    os.makedirs(PUBLIC_ART, exist_ok=True)
    os.makedirs(ASSETS_ICONS, exist_ok=True)
    os.makedirs(PUBLIC_ICONS, exist_ok=True)

    ref_illus_uri = encode_uri(REF_ILLUS)
    ref_icon_uri = encode_uri(REF_ICON)

    def gen_illus(item):
        name, (ratio, prompt) = item
        out_png = os.path.join(ASSETS_ART, f"{name}.png")
        out_webp = os.path.join(PUBLIC_ART, f"{name}.webp")
        raw = call_openrouter(prompt, ref_illus_uri, ratio, MODEL_HQ)
        with open(out_png, "wb") as f:
            f.write(raw)
        im = Image.open(out_png).convert("RGB")
        im.save(out_webp, "WEBP", quality=88)
        print(f"  [ILLUS OK] {name} ({im.size})")
        return name

    def gen_icon(item):
        name, desc = item
        prompt = f"{desc} {ICON_STYLE}"
        raw = call_openrouter(prompt, ref_icon_uri, "1:1", MODEL_FAST)
        out_512 = os.path.join(ASSETS_ICONS, f"{name}.png")
        out_256 = os.path.join(PUBLIC_ICONS, f"{name}.png")
        extract_clean_rgba_icon(raw, out_512, out_256)
        print(f"  [ICON OK] {name}")
        return name

    print("Generating 14 bespoke Risograph illustrations + 2 Saul Bass icons in parallel...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(gen_illus, it) for it in NEW_ILLUS.items()]
        futs += [ex.submit(gen_icon, it) for it in NEW_ICONS.items()]
        for fut in concurrent.futures.as_completed(futs):
            fut.result()

    # Build quick visual verification contact sheet of all 16 new assets
    sheet = Image.new("RGB", (1600, 1200), (244, 239, 225))
    all_names = list(NEW_ILLUS.keys()) + list(NEW_ICONS.keys())
    for idx, nm in enumerate(all_names):
        r, c = divmod(idx, 4)
        x0, y0 = c * 400 + 14, r * 300 + 14
        if nm in NEW_ILLUS:
            im = Image.open(os.path.join(ASSETS_ART, f"{nm}.png")).convert("RGB")
        else:
            src = Image.open(os.path.join(ASSETS_ICONS, f"{nm}.png")).convert("RGBA")
            im = Image.new("RGB", src.size, (255, 253, 247))
            im.paste(src, (0, 0), src)
        im.thumbnail((372, 272), Image.Resampling.LANCZOS)
        sheet.paste(im, (x0 + (372 - im.width) // 2, y0 + (272 - im.height) // 2))
    sheet.save("/tmp/riso_expansion_contact_sheet.png", optimize=True)
    print("ALL 16 EXPANSION ASSETS GENERATED! Sheet: /tmp/riso_expansion_contact_sheet.png")


if __name__ == "__main__":
    main()
