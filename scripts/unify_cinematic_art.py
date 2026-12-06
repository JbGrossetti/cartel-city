#!/usr/bin/env python3
"""
Cartel City — v6 Full Visual Unification (New-Role Cinematic Negative-Space Style x Black + Color-on-Top Icon Style)
Uses our user-approved riso_role_godfather.png and riso_role_mayor.png as strict style reference anchors
to regenerate the Box Cover, 6 Objective illustrations, 3 Syndicate/Venue-Type illustrations, and 2 Tier-3 Venue Banners
so 100% of the game shares ONE cohesive, iconic, dominant-negative-space Saul Bass x Mucho Barcelona art language!
"""

import base64
import concurrent.futures
import json
import os
import urllib.request
from PIL import Image

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_HQ = "google/gemini-3.1-flash-image"

ASSETS_ART = "/home/antigravity/cartel-city/assets/art_riso"
PUBLIC_ART = "/home/antigravity/cartel-city/public/art"

REF_GODFATHER = os.path.join(ASSETS_ART, "riso_role_godfather.png")
REF_MAYOR = os.path.join(ASSETS_ART, "riso_role_mayor.png")

UNIFIED_STYLE = (
    "Match the EXACT minimalist cinematic poster art style of the two attached reference illustrations: "
    "DOMINANT NEGATIVE SPACE (65% to 75% of the entire canvas MUST remain completely empty, clean flat warm archival cream paper #F4EFE1). "
    "Razor-sharp pitch-ink-black (#16161B) geometric silhouettes paired with bold flat Risograph color overlays/beams layered cleanly on top in "
    "fluorescent coral-red (#F04E3E), electric cobalt blue (#1E5CE6), mustard yellow (#F4C427), and riso teal (#149B7A), with subtle dry paper grain. "
    "FULL-BLEED composition extending cleanly to all edges (NEVER draw a poster mockup, inner frame, or drop shadow border). "
    "ONE monumental iconic visual metaphor with breathtaking graphic restraint. "
    "STRICTLY NO confetti, NO crowded scenes, NO starburst explosions, NO busy backgrounds, NO text, NO letters, NO numbers."
)

UNIFIED_SPECS = {
    # 1. FLAGSHIP BOX COVER & WEB TITLE HERO (1:1)
    "riso_cover_art": (
        "1:1",
        "Iconic flagship board-game box cover illustration matching the attached reference posters: "
        "65% vast empty clean warm archival cream paper (#F4EFE1) sky. "
        "Along a razor-thin minimalist black horizon at the lower third stand TWO sleek pitch-black silhouette syndicate partners in tailored suits and fedoras (one holding a briefcase, one looking across), "
        "casting monumental sweeping geometric diagonal shadows and light-beams upward into the empty sky in fluorescent coral (#F04E3E), electric cobalt (#1E5CE6), and mustard yellow (#F4C427) "
        "that interlock to form stylized minimalist city skyscrapers crowned by a single bold geometric mustard crown peak. "
        "Ultra-clean, cinematic, museum-grade graphic design. " + UNIFIED_STYLE
    ),

    # 2. SIX BESPOKE OBJECTIVE A ILLUSTRATIONS (4:3)
    "riso_obj_hostages": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'Ransom Empire': 75% vast empty warm cream paper (#F4EFE1). "
        "Centered in the lower half are THREE sharp, stylized pitch-black geometric VIP silhouette profiles standing in a clean line, "
        "each wearing a single crisp diagonal blindfold ribbon cutting across their eyes in fluorescent coral (#F04E3E), electric cobalt (#1E5CE6), and mustard yellow (#F4C427), "
        "casting one long unified diagonal cobalt shadow beam to the right. " + UNIFIED_STYLE
    ),
    "riso_obj_drug_stash": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'White Gold Stash': 75% vast empty warm cream paper (#F4EFE1). "
        "Anchored cleanly in the lower center is ONE monumental stacked pyramid of three sharp pitch-black geometric contraband parcels strapped with crisp white bands, "
        "sliced by ONE sweeping electric-cobalt (#1E5CE6) and riso-teal (#149B7A) diagonal spotlight beam rising into the empty cream space. " + UNIFIED_STYLE
    ),
    "riso_obj_armory": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'Secret Armory': 75% vast empty warm cream paper (#F4EFE1). "
        "One bold, razor-sharp pitch-black silhouette of a classic mid-century submachine gun angled dynamically across the lower center, "
        "intersected by a dramatic sweeping diagonal fluorescent-coral (#F04E3E) and mustard-yellow (#F4C427) spotlight slash cutting from upper-left to bottom-right. " + UNIFIED_STYLE
    ),
    "riso_obj_narco_kingpin": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'Kingpin of Narco': 75% vast empty warm cream paper (#F4EFE1). "
        "At the bottom stands a single sharp pitch-black silhouetted boss in a fedora holding a sleek Erlenmeyer flask, "
        "casting a colossal rising diagonal electric-cobalt (#1E5CE6) and riso-teal (#149B7A) geometric shadow shaped like a sharp laboratory spire and crown up into the vast cream sky. " + UNIFIED_STYLE
    ),
    "riso_obj_warlord": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'Warlord': 75% vast empty warm cream paper (#F4EFE1). "
        "Standing atop a stark minimalist pitch-black architectural skyscraper peak at the bottom edge is one lone commanding silhouetted figure, "
        "backed by TWO dramatic crossing diagonal searchlight beams in fluorescent coral (#F04E3E) and mustard yellow (#F4C427) slicing cleanly across the vast empty cream sky. " + UNIFIED_STYLE
    ),
    "riso_obj_supply_chain": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'Full Supply Chain': 75% vast empty warm cream paper (#F4EFE1). "
        "Three razor-sharp geometric color ribbons in riso teal (#149B7A), electric cobalt (#1E5CE6), and fluorescent coral (#F04E3E) weave cleanly from left to right across empty cream space, "
        "converging sharply onto ONE sleek pitch-black minimalist warehouse silhouette anchored at the lower right. " + UNIFIED_STYLE
    ),

    # 3. THREE SYNDICATE / HEIST / CASINO ILLUSTRATIONS (4:3)
    "riso_bank_heist": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'Bank Heist / Vault Breakers': 70% vast empty warm cream paper (#F4EFE1). "
        "A monumental stark pitch-black circular bank vault door with spoked wheel sits slightly cracked open on the left, "
        "unleashing ONE dramatic razor-sharp diagonal wedge of glowing mustard-yellow (#F4C427) and fluorescent-coral (#F04E3E) light sweeping cleanly across the empty cream floor where one tiny black silhouetted thief steps inside. " + UNIFIED_STYLE
    ),
    "riso_casino_caper": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'Casino Caper / Neon Strip': 75% vast empty warm cream paper (#F4EFE1). "
        "One giant iconic razor-sharp pitch-black poker spade silhouette rises cleanly from the bottom center, "
        "overlaid by a single crisp tumbling geometric mustard-gold die and one sweeping diagonal electric-cobalt (#1E5CE6) spotlight slash cutting across the vast empty cream space. " + UNIFIED_STYLE
    ),
    "riso_city_chaos": (
        "4:3",
        "Cinematic minimalist Saul Bass illustration for 'Syndicate Conquest': 75% vast empty warm cream paper (#F4EFE1). "
        "A razor-sharp minimalist pitch-black modernist skyline strip spans the very bottom edge, "
        "dramatically illuminated by ONE huge geometric X of crossing diagonal beams in riso teal (#149B7A) and fluorescent coral (#F04E3E) rising cleanly into the vast empty cream sky. " + UNIFIED_STYLE
    ),

    # 4. TWO EPIC TIER-3 VENUE BANNERS (16:9)
    "riso_venue_big_bank": (
        "16:9",
        "Wide 16:9 cinematic minimalist Saul Bass banner for 'Big Bank Federal Reserve': 65% clean warm archival cream paper (#F4EFE1). "
        "Centered is a monumental pitch-black geometric silhouette of classical bank columns framing a single gleaming mustard-gold (#F4C427) circular vault wheel, "
        "dramatically sliced by ONE razor-sharp diagonal fluorescent-coral (#F04E3E) shadow beam extending cleanly across the wide frame. " + UNIFIED_STYLE
    ),
    "riso_venue_big_jack": (
        "16:9",
        "Wide 16:9 cinematic minimalist Saul Bass banner for 'Big Jack Luxury Casino': 65% clean warm archival cream paper (#F4EFE1). "
        "Centered is a monumental pitch-black geometric silhouette of a palace skyline crowned by ONE giant iconic poker spade and mustard-gold (#F4C427) crown, "
        "sliced dramatically by ONE sweeping diagonal electric-cobalt (#1E5CE6) searchlight beam across the wide frame. " + UNIFIED_STYLE
    ),
}


def encode_uri(path: str) -> str:
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")


def call_openrouter(prompt: str, ref1: str, ref2: str, ratio: str) -> bytes:
    payload = {
        "model": MODEL_HQ,
        "modalities": ["image", "text"],
        "image_config": {"aspect_ratio": ratio},
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": ref1}},
                    {"type": "image_url", "image_url": {"url": ref2}},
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
            "X-Title": "Cartel City v6 Unified Cinematic Art",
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
    ref1 = encode_uri(REF_GODFATHER)
    ref2 = encode_uri(REF_MAYOR)

    def worker(item):
        name, (ratio, prompt) = item
        raw = call_openrouter(prompt, ref1, ref2, ratio)
        out_png = os.path.join(ASSETS_ART, f"{name}.png")
        out_webp = os.path.join(PUBLIC_ART, f"{name}.webp")
        with open(out_png, "wb") as f:
            f.write(raw)
        im = Image.open(out_png).convert("RGB")
        im.save(out_webp, "WEBP", quality=90)
        print(f"  [UNIFIED OK] {name} ({im.size})")
        return name

    print("Generating 12 unified New-Role style cinematic illustrations in parallel...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(worker, it) for it in UNIFIED_SPECS.items()]
        for fut in concurrent.futures.as_completed(futs):
            fut.result()

    # Build 4x3 contact sheet to verify 100% cohesive style across ALL 12 new pieces!
    sheet = Image.new("RGB", (1680, 1260), (244, 239, 225))
    names = list(UNIFIED_SPECS.keys())
    for idx, nm in enumerate(names):
        r, c = divmod(idx, 4)
        im = Image.open(os.path.join(ASSETS_ART, f"{nm}.png")).convert("RGB")
        im.thumbnail((390, 390), Image.Resampling.LANCZOS)
        x0 = 15 + c * 415 + (390 - im.width) // 2
        y0 = 15 + r * 415 + (390 - im.height) // 2
        sheet.paste(im, (x0, y0))
    sheet.save("/tmp/unified_v6_contact_sheet.png", optimize=True)
    print("ALL 12 UNIFIED ARTWORKS GENERATED! Contact sheet: /tmp/unified_v6_contact_sheet.png")


if __name__ == "__main__":
    main()
