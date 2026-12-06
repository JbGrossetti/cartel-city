#!/usr/bin/env python3
"""
Cartel City — Rework v5:
  1. Vivid Architectural Top-Down Illustrated City Board (riso_board_map.png) — truly looks like a stylized living city!
  2. 3 Cinematic Minimalist Saul Bass Role Posters (dominant 65%+ negative space, zero clutter/confetti)
  3. 6 Cinematic Minimalist Saul Bass Event Posters (dominant 65%+ negative space, one monumental graphic metaphor each)
"""

import base64
import concurrent.futures
import json
import os
import urllib.request
from PIL import Image, ImageDraw, ImageFont

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_HQ = "google/gemini-3.1-flash-image"

ASSETS_ART = "/home/antigravity/cartel-city/assets/art_riso"
PUBLIC_ART = "/home/antigravity/cartel-city/public/art"

CINEMATIC_STYLE = (
    "Ultra-clean minimalist mid-century graphic poster art in the style of Saul Bass, Olly Moss, and Mucho Barcelona: "
    "DOMINANT NEGATIVE SPACE (65% to 75% of the entire canvas MUST remain completely empty, clean, flat warm archival cream paper #F4EFE1). "
    "Strictly limited flat Risograph screenprint ink palette of ONLY 3 to 4 colors: pitch ink-black (#16161B), fluorescent coral-red (#F04E3E), "
    "electric cobalt blue (#1E5CE6), and mustard yellow (#F4C427), with subtle dry risograph paper grain. "
    "Cinematic film-poster framing, razor-sharp geometric paper-cut silhouettes, bold dramatic diagonal light or shadow, "
    "ONE single iconic focal subject with breathtaking visual restraint. "
    "STRICTLY NO confetti, NO cluttered crowds, NO starburst explosions, NO busy backgrounds, NO text, NO letters, NO numbers, NO borders."
)

REWORK_SPECS = {
    # 1. VIVID ILLUSTRATED CITY BOARD MAP (Architectural Top-Down Risograph City!)
    "riso_board_map": (
        "16:9",
        "Crisp top-down / slight-oblique architectural board game city map illustration in modern Mucho Barcelona x Saul Bass Risograph style, "
        "vividly representing a real stylized coastal metropolis from directly above: "
        "bold crisp dark charcoal city avenues and boulevards forming an organized urban street grid with tiny white crosswalks, roundabouts, and miniature retro cars; "
        "a rich teal-turquoise coastal harbor bay with piers, tiny speedboats, and waterfront promenade along the outer edges; "
        "lush geometric green-teal city parks with tiny palm trees and circular fountains; "
        "colorful flat-roofed mid-century modernist city blocks, rooftop pools, helipads, and bold architectural rooftops in warm archival cream (#F4EFE1), "
        "fluorescent coral (#F04E3E), electric cobalt (#1E5CE6), mustard yellow (#F4C427), and risograph teal (#149B7A), with crisp diagonal architectural sun shadows. "
        "Clean graphic poster clarity, rich and unmistakable as a living illustrated city map, balanced across the entire 16:9 frame so an 8x6 board-game grid integrates harmoniously with the streets. "
        "ZERO text, ZERO words, ZERO street names, ZERO letters, ZERO numbers."
    ),

    # 2. THREE CINEMATIC NEGATIVE-SPACE ROLE POSTERS
    "riso_role_mayor": (
        "3:4",
        "Cinematic Saul Bass minimalist poster for 'The Mayor': 70% vast empty warm cream paper (#F4EFE1) sky. "
        "At the bottom third, a single sharp pitch-black geometric silhouette portrait of a suave crooked mayor in tailored suit and bow-tie looking up with a sly smirk, "
        "wearing one bold diagonal fluorescent-coral sash, with a single crisp monumental mustard-gold geometric crown hovering cleanly above his head in the vast empty space. "
        "One dramatic diagonal cobalt shadow beam cuts softly behind him. " + CINEMATIC_STYLE
    ),
    "riso_role_commissioner": (
        "3:4",
        "Cinematic Saul Bass film-noir poster for 'The Commissioner': 65% vast empty warm cream paper (#F4EFE1) and one sweeping diagonal deep electric-cobalt shadow plane. "
        "Dramatic tight sculptural silhouette of a sharp police commissioner's peaked cap and iconic mirrored aviator sunglasses positioned cleanly in the lower-center frame, "
        "with a single gleaming mustard-gold 6-point sheriff star badge catching a razor-sharp diagonal light beam. Pure Vertigo / Catch Me If You Can cool swagger. " + CINEMATIC_STYLE
    ),
    "riso_role_godfather": (
        "3:4",
        "Cinematic Saul Bass minimalist poster for 'The Godfather': 70% vast empty warm archival cream paper (#F4EFE1). "
        "Dramatic low-angle composition: a lone pitch-black silhouette figure in a sharp trench coat and fedora standing calmly on a narrow minimalist horizon at the very bottom, "
        "casting an enormous, looming fluorescent-coral and deep-cobalt geometric shadow that rises up the vast empty cream wall behind him and ends in three giant sharp crown points. " + CINEMATIC_STYLE
    ),

    # 3. SIX CINEMATIC NEGATIVE-SPACE EVENT POSTERS
    "riso_evt_economic_crisis": (
        "4:3",
        "Cinematic minimalist Saul Bass poster for 'Economic Crisis': 75% vast clean warm cream paper (#F4EFE1) negative space. "
        "One monumental, razor-sharp fluorescent-coral jagged zigzag crash arrow plunging diagonally from top-left down to bottom-right, "
        "cracking a single sleek pitch-black skyscraper silhouette at the bottom edge into three crisp geometric fragments. Stark, dramatic, iconic. " + CINEMATIC_STYLE
    ),
    "riso_evt_construction_boom": (
        "4:3",
        "Cinematic minimalist Saul Bass poster for 'Construction Boom': 75% vast clean warm cream paper (#F4EFE1) negative space. "
        "One bold, ultra-clean geometric mustard-yellow and pitch-black tower crane arm extending horizontally from the far left edge across empty sky, "
        "lowering a single crisp electric-cobalt architectural building block on one taut black cable toward a razor-thin minimalist skyline strip at the very bottom. " + CINEMATIC_STYLE
    ),
    "riso_evt_negotiation": (
        "4:3",
        "Cinematic minimalist Saul Bass poster for 'Friendly Negotiation': 70% vast clean negative space on warm cream paper (#F4EFE1) with one bold diagonal cobalt shadow slash. "
        "Two sleek pitch-black suited arms extending cleanly from opposite left and right edges to meet in a single razor-sharp central handshake, "
        "with one crisp mustard-yellow and coral playing card tucked slyly between their cuffs as the sole focal accent. " + CINEMATIC_STYLE
    ),
    "riso_evt_season_change": (
        "4:3",
        "Cinematic minimalist Saul Bass poster for 'Change of Season': 75% vast clean warm cream paper (#F4EFE1) negative space. "
        "Floating effortlessly in the upper center is one monumental minimalist geometric circle cleanly quartered into four seasonal graphic quadrants "
        "(mustard sun, coral leaf, cobalt raindrop, teal crescent) casting a crisp long shadow down onto a tiny minimal pitch-black city skyline strip along the bottom edge. " + CINEMATIC_STYLE
    ),
    "riso_evt_weekend": (
        "4:3",
        "Cinematic overhead Saul Bass poster for 'Cartel Weekend': 75% vast clean warm cream paper (#F4EFE1) negative space. "
        "Stark bird's-eye top-down view of ONE sleek pitch-black mid-century getaway coupe speeding diagonally toward the upper-right corner, "
        "leaving two dramatic, razor-sharp sweeping Risograph tire-skid ribbons in fluorescent coral and electric cobalt curving gracefully across the vast empty cream canvas. " + CINEMATIC_STYLE
    ),
    "riso_evt_snap_elections": (
        "4:3",
        "Cinematic minimalist Saul Bass poster for 'Snap Elections': 75% vast clean warm cream paper (#F4EFE1) negative space. "
        "At the bottom center sits one stark monumental geometric electric-cobalt ballot box seen in dramatic low-angle perspective; "
        "falling cleanly from the vast empty cream space above is a single crisp coral-edged ballot envelope dropping into the dark slot, "
        "illuminated by one dramatic diagonal mustard spotlight triangle. " + CINEMATIC_STYLE
    ),
}


def call_openrouter_text_only(prompt: str, ratio: str) -> bytes:
    payload = {
        "model": MODEL_HQ,
        "modalities": ["image", "text"],
        "image_config": {"aspect_ratio": ratio},
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {OPENROUTER_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/JbGrossetti/cartel-city",
            "X-Title": "Cartel City Cinematic Rework v5",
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


def main():
    def worker(item):
        name, (ratio, prompt) = item
        raw = call_openrouter_text_only(prompt, ratio)
        out_png = os.path.join(ASSETS_ART, f"{name}.png")
        out_webp = os.path.join(PUBLIC_ART, f"{name}.webp")
        with open(out_png, "wb") as f:
            f.write(raw)
        im = Image.open(out_png).convert("RGB")
        im.save(out_webp, "WEBP", quality=90)
        print(f"  [REWORK OK] {name} ({im.size})")
        return name

    print("Generating 10 reworked cinematic artworks (1 City Board + 3 Roles + 6 Events)...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(worker, it) for it in REWORK_SPECS.items()]
        for fut in concurrent.futures.as_completed(futs):
            fut.result()

    # Contact sheet for instant visual review!
    sheet = Image.new("RGB", (1800, 1200), (244, 239, 225))
    order = [
        "riso_board_map", "riso_role_mayor", "riso_role_commissioner", "riso_role_godfather",
        "riso_evt_economic_crisis", "riso_evt_construction_boom", "riso_evt_negotiation",
        "riso_evt_season_change", "riso_evt_weekend", "riso_evt_snap_elections",
    ]
    # Top row: wide city map (left 2 cols) + 3 tall roles (right 3 slots)
    bm = Image.open(os.path.join(ASSETS_ART, "riso_board_map.png")).convert("RGB")
    bm.thumbnail((760, 460), Image.Resampling.LANCZOS)
    sheet.paste(bm, (20, 20))
    for i, nm in enumerate(order[1:4]):
        im = Image.open(os.path.join(ASSETS_ART, f"{nm}.png")).convert("RGB")
        im.thumbnail((310, 460), Image.Resampling.LANCZOS)
        sheet.paste(im, (810 + i * 325, 20))
    # Bottom 2 rows: 6 events (3x2)
    for idx, nm in enumerate(order[4:]):
        r, c = divmod(idx, 3)
        im = Image.open(os.path.join(ASSETS_ART, f"{nm}.png")).convert("RGB")
        im.thumbnail((560, 320), Image.Resampling.LANCZOS)
        sheet.paste(im, (25 + c * 590, 515 + r * 340))
    sheet.save("/tmp/rework_v5_contact_sheet.png", optimize=True)
    print("DONE! Contact sheet saved to /tmp/rework_v5_contact_sheet.png")


if __name__ == "__main__":
    main()
