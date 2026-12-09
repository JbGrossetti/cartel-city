#!/usr/bin/env python3
"""
Cartel City — Full Illustration Overhaul with Google Nano Banana 3 (OpenRouter: google/gemini-nano-banana-3).
Replaces every flat/AI-slop illustration across the entire game with gritty, richly detailed,
cinematic, human-painted gouache, oil impasto & ink-and-wash artwork in cohesive M4 Luis Barragán
coastal noir colorimetry.

Covers all 45 hero illustrations:
  - 1 Box Cover Ensemble (riso_cover_art)
  - 3 City Hall Role Plaques (Mayor, 1-Star Commissioner, Godfather) -> also synced to Objectives B_01..B_03
  - 11 Non-Role Secret Objectives (A_01..A_07, B_04..B_07)
  - 6 Surprise City Events (economic_crisis, construction_boom, negotiation, season_change, weekend, snap_elections)
  - 12 Unique Banks (bank_1a..3d, escalating Tiers 1 -> 2 -> 3)
  - 12 Unique Casinos (casino_1a..3d, escalating Tiers 1 -> 2 -> 3)
"""

import argparse
import base64
import concurrent.futures
import io
import json
import os
import sys
import time
import urllib.request
import urllib.error
from PIL import Image, ImageOps

ROOT = "/home/antigravity/cartel-city"
RAW_DIR = os.path.join(ROOT, "assets", "art_nb3_raw")
ART_RISO = os.path.join(ROOT, "assets", "art_riso")
ART_OBJ = os.path.join(ROOT, "assets", "art_objectives")
ART_VEN = os.path.join(ROOT, "assets", "art_venues")
PUB_ART = os.path.join(ROOT, "public", "art")
PUB_OBJ = os.path.join(ROOT, "public", "art", "objectives")
PUB_VEN = os.path.join(ROOT, "public", "art", "venues")

MODEL = "google/gemini-nano-banana-3"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Master anti-AI-slop, deeply human-painted artistic manifesto appended to every prompt
STYLE_CORE = (
    "Authentic human-painted editorial illustration in thick matte gouache, expressive oil impasto palette-knife strokes, "
    "raw charcoal underdrawing, dry-brush ink crosshatching, and subtle warm 300gsm Arches cold-press paper grain. "
    "Artistic lineage: Disco Elysium painterly grit meets Alberto Mielgo atmospheric cinema, Robert Valley expressive angularity, "
    "and Sean Phillips neo-noir graphic novel storytelling. "
    "Strictly NOT smooth AI airbrushing, NOT glossy 3D CGI, NOT sterile flat vector clipart, NOT plastic skin, NOT generic symmetrical stock art. "
    "Every surface shows visible bristle marks, layered glazing, broken-color highlights, scraped paint edges, and human imperfection. "
    "Colorimetry: Luis Barragán coastal twilight chiaroscuro — deep velvety midnight-teal shadows (#0D1922), oxblood crimson (#8A1A26), "
    "bougainvillea magenta-pink (#E2528F), coastal pool teal (#186276 / #48A8B6), sunlit marigold-amber rim light (#E9A63B / #FECE60), "
    "and warm archival travertine limestone cream (#F3EBDA). "
    "Strictly NO text, NO letters, NO numbers, NO watermarks, NO borders, NO card frames."
)

CHARACTER_BG_RULE = (
    "Composition: dominant clean warm travertine cream (#F3EBDA) hand-painted paper negative space across the upper 38-45% and outer margins "
    "so the silhouette and rising geometric architectural backdrop breathe dramatically on a poster/card. "
    "No 1920s mafia fedoras, no bowler hats, no mobster trench coats — sharp contemporary coastal crime-drama wardrobe."
)

SCENE_RULE = (
    "Full-bleed cinematic composition with rich foreground, midground, and atmospheric background depth, "
    "dramatic low-angle or Dutch-tilt cinema camera framing, lived-in storytelling micro-details, haze, wet reflections, "
    "and stark chiaroscuro lighting."
)

# -------------------------------------------------------------------------
# COMPLETE 45-ILLUSTRATION MANIFEST
# -------------------------------------------------------------------------
ITEMS = [
    # ==================== 1. BOX COVER (1) ====================
    {
        "id": "cover",
        "category": "cover",
        "aspect": "1:1",
        "size": (1024, 1024),
        "outputs": [
            (os.path.join(ART_RISO, "riso_cover_art.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_cover_art.webp"), "WEBP"),
        ],
        "prompt": (
            "Cinematic indie board-game cover painting of four diverse, razor-sharp contemporary cartel syndicate leaders standing staggered "
            "in dramatic low-angle tension along the lower half of the composition, beneath a soaring, slightly tilted geometric Luis Barragán "
            "architectural crown monolith painted in fractured bougainvillea pink (#E2528F), coastal teal (#186276), and sunburst gold (#E9A63B) "
            "rising into vast warm travertine cream (#F3EBDA) paper sky. "
            "The four non-NPC, intensely human characters (50/50 women and men, global cast — zero fedoras): "
            "1) Center-left lead: fierce Latina syndicate boss in an unbuttoned bougainvillea-pink tailored blazer over a dark silk top, tinted aviator shades catching warm sunset glare, cigarette smoke curling past her jaw; "
            "2) Left: sharp East Asian female Mayor in charcoal linen suit with a crimson-and-gold ceremonial sash, cool calculating gaze; "
            "3) Center-right: weathered older Black Godfather with silver beard, tortoiseshell glasses, dark oxblood open-collar shirt under a midnight linen jacket, scarred knuckle resting on a brass lighter; "
            "4) Right: gritty North African/Arab lieutenant in rolled-sleeve teal work shirt, windblown dark hair, intense side-glance. "
            "Dramatic golden-hour side key light raking across cheekbones and jawlines, deep coastal-midnight shadow falloff, atmospheric dusk haze at their waists, "
            "visible oil-knife slabs, gouache brushwork, raw charcoal contour lines, and generous clean #F3EBDA negative space across the upper half and outer edges. "
            + CHARACTER_BG_RULE + " " + STYLE_CORE
        ),
    },

    # ==================== 2. CITY HALL ROLES (3 -> ALSO OBJECTIVES B_01..B_03) ====================
    {
        "id": "role_mayor",
        "category": "roles",
        "aspect": "3:4",
        "size": (900, 1050),
        "outputs": [
            (os.path.join(ART_RISO, "riso_role_mayor.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_role_mayor.webp"), "WEBP"),
            (os.path.join(ART_OBJ, "obj_B_01.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_B_01.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_B_01.webp"), "WEBP"),
        ],
        "prompt": (
            "Expressive human-painted character portrait of 'The Mayor' of Cartel City: a magnetic, razor-sharp East Asian woman in her late 30s "
            "wearing an impeccably tailored dark slate-charcoal blazer draped with a painted bougainvillea-pink and sunburst-gold ceremonial mayoral sash, "
            "dark sunglasses reflecting coastal twilight, adjusting her cuff with cool political menace and slight wry smirk. "
            "Behind her shoulder rises a bold tilted geometric Luis Barragán architectural crown monolith in fractured bougainvillea pink, deep teal, and gold "
            "with rough painterly ink edges, framed by vast clean warm travertine cream (#F3EBDA) negative space across the top 38% and breathing side margins. "
            "Anchored cleanly along the lower 62% of the frame (waist-up portrait pulled back with generous headroom). "
            "Harsh golden-hour chiaroscuro lighting from the left, deep velvety #0D1922 shadows, thick impasto paint touches on cheekbones, blazer lapels, and sash folds, "
            "charcoal sketch lines showing through matte gouache. "
            + CHARACTER_BG_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "role_commissioner",
        "category": "roles",
        "aspect": "3:4",
        "size": (900, 1050),
        "outputs": [
            (os.path.join(ART_RISO, "riso_role_commissioner.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_role_commissioner.webp"), "WEBP"),
            (os.path.join(ART_OBJ, "obj_B_02.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_B_02.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_B_02.webp"), "WEBP"),
        ],
        "prompt": (
            "Expressive human-painted character portrait of 'The Commissioner' of Cartel City: a tough, charismatic Latina police commissioner in her 40s "
            "in a dark coastal-teal tactical uniform shirt with rolled sleeves, brass badge glinting, dark polarized sunglasses, leaning slightly forward with gritty authority. "
            "CRITICAL DETAIL: her dark peaked officer cap bears STRICTLY ONE SINGLE GOLD STAR emblem centered on the front (never multiple stars). "
            "Behind her rises a bold angular diagonal Luis Barragán architectural shard beam in deep coastal teal (#186276), bougainvillea pink (#E2528F), and marigold gold (#E9A63B) "
            "with raw dry-brush edges, framed by vast clean warm travertine cream (#F3EBDA) negative space across the upper 38% and outer margins. "
            "Waist-up portrait pulled back to the lower 62% with generous headroom. "
            "Harsh sunlit side-key light, deep smoky midnight shadows, visible oil-pastel and palette-knife paint texture across jaw, uniform folds, and leather strap. "
            + CHARACTER_BG_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "role_godfather",
        "category": "roles",
        "aspect": "3:4",
        "size": (900, 1050),
        "outputs": [
            (os.path.join(ART_RISO, "riso_role_godfather.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_role_godfather.webp"), "WEBP"),
            (os.path.join(ART_OBJ, "obj_B_03.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_B_03.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_B_03.webp"), "WEBP"),
        ],
        "prompt": (
            "Expressive human-painted character portrait of 'The Godfather' of Cartel City: a commanding, weathered Black syndicate patriarch in his late 50s "
            "with close-cropped silver-flecked hair and beard (NO hat, NO fedora), amber-tinted geometric glasses, open-collar deep oxblood silk shirt under a heavy dark charcoal linen jacket, "
            "weathered hands, calm intimidating eyes that have seen every betrayal in the city. "
            "Behind him rises an asymmetrical tilted Luis Barragán architectural tower monolith in oxblood crimson (#8A1A26), bougainvillea pink (#E2528F), and sunburst marigold (#E9A63B) "
            "crowned with jagged painterly spires, set against vast clean warm travertine cream (#F3EBDA) paper negative space across the upper 38% and side margins. "
            "Waist-up portrait pulled back to the lower 62% with generous headroom. "
            "Dramatic golden-hour raking chiaroscuro light, deep velvety indigo-black shadows, tactile impasto brushwork on brow lines, beard, and jacket texture. "
            + CHARACTER_BG_RULE + " " + STYLE_CORE
        ),
    },

    # ==================== 3. SECRET OBJECTIVES — PILE A (7) & PILE B NON-ROLE (4) ====================
    {
        "id": "obj_A_01",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_A_01.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_A_01.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_A_01.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_obj_drug_stash.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_obj_drug_stash.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted neo-noir still life for 'White Gold' (smuggler drug stash): inside a dimly lit coastal cinderblock warehouse at dusk, "
            "a scarred wooden shipping crate pried open with a rusted crowbar revealing stacked wax-paper bricks dusted with fine powder, a brass hanging scale, "
            "and bougainvillea-pink twilight light slicing diagonally through high dusty louver vents onto oil-stained concrete. "
            "Painterly floating dust motes, tangled harbor rope, dramatic chiaroscuro, rich oil impasto and ink-wash detail. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_A_02",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_A_02.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_A_02.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_A_02.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_obj_armory.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_obj_armory.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted neo-noir scene for 'Secret Armory': a hidden underground concrete bunker lit by a single swinging amber work-lamp, "
            "open olive-drab and oxblood-stamped steel munition crates packed with oiled steel rifles, brass shell casings scattered on a workbench, "
            "heavy padlock chains hanging from iron pegboards, dramatic crimson-and-teal shadows and glistening oil reflections painted in thick gouache and palette-knife strokes. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_A_03",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_A_03.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_A_03.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_A_03.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_obj_hostages.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_obj_hostages.webp"), "WEBP"),
        ],
        "prompt": (
            "Moody, dramatic human-painted thriller scene for 'Ransom Empire': a tense backlit silhouette of a sunlit Mediterranean hacienda balcony at golden hour, "
            "tall wrought-iron villa gates half-shut casting long dramatic bars of shadow across terracotta tile, a vintage rotary ransom telephone sitting on a weathered limestone parapet "
            "beside a crumpled leather briefcase and fluttering bougainvillea petals, cinematic suspense, painterly chiaroscuro without graphic violence. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_A_04",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_A_04.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_A_04.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_A_04.webp"), "WEBP"),
        ],
        "prompt": (
            "Atmospheric human-painted noir scene for 'Untouchable' (10 Corruption): an opulent backroom table inside a smoky coastal restaurant after hours, "
            "heavy manila bribe envelopes sealed with oxblood wax, thick stacks of crisp bills held by brass clips, a half-full crystal rocks glass catching amber lamp glow, "
            "and two shadowy gloved hands sliding a gold-plated fountain pen across an official city permit dossier. Rich painterly smoke and impasto lighting. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_A_05",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_A_05.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_A_05.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_A_05.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_obj_narco_kingpin.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_obj_narco_kingpin.webp"), "WEBP"),
        ],
        "prompt": (
            "Cinematic human-painted scene for 'Kingpin of Narco': a rain-slicked midnight coastal smuggling pier seen from a dramatic low angle, "
            "a sleek matte-black twin-engine speedboat idling beside a rusted harbor crane, glowing bougainvillea-magenta and turquoise dock lamps reflecting in dark choppy water, "
            "silhouetted crew hauling waterproof duffel bags up wet stone steps into coastal mist, expressive ink-and-gouache impasto brushwork. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_A_06",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_A_06.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_A_06.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_A_06.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_obj_warlord.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_obj_warlord.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted cinema scene for 'Warlord': inside an industrial steel foundry and arms workshop at night, "
            "sparks showering like molten gold from a metal lathe, racks of heavy steel hardware silhouetted against blazing oxblood furnace light and cold teal skylight, "
            "an armored matte-black convoy SUV parked outside the rolled-up corrugated hangar door in swirling exhaust smoke. Bold palette-knife impasto and raw charcoal lines. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_A_07",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_A_07.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_A_07.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_A_07.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_obj_supply_chain.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_obj_supply_chain.webp"), "WEBP"),
        ],
        "prompt": (
            "Richly detailed human-painted architectural scene for 'Full Supply Chain': a bustling twilight coastal freight yard with stacked Luis Barragán colored shipping containers "
            "(teal, oxblood, marigold, travertine), a yellow gantry crane silhouetted against a bruised pink-and-gold sunset sky, "
            "forklifts loading numbered wooden pallets beside an illuminated warehouse bay and docked cargo barge. Gritty painterly perspective, thick gouache texture. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_B_04",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_B_04.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_B_04.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_B_04.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_casino_caper.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_casino_caper.webp"), "WEBP"),
        ],
        "prompt": (
            "Cinematic human-painted nightscape for 'Neon Strip Monopoly' (3 Casinos): a sweeping wet-asphalt boulevard view of Cartel City's Plaza Central at midnight, "
            "three dazzling modernist Art-Deco casino facades glowing with bougainvillea-pink, warm amber, and electric-teal marquee reflections rippling across rain-drenched pavement, "
            "vintage sports cars parked under towering palm silhouettes, moody noir humidity and painterly impasto brushstrokes. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_B_05",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_B_05.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_B_05.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_B_05.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_venue_big_jack.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_venue_big_jack.webp"), "WEBP"),
        ],
        "prompt": (
            "Opulent gritty human-painted interior scene for 'Take the Big Jack' (3-star mega-casino): a towering high-roller penthouse roulette salon overlooking the midnight coastal bay, "
            "dramatic chandelier light cutting through cigar haze onto a spinning mahogany-and-brass roulette wheel, tall stacks of clay chips, "
            "bougainvillea-neon city skyline glittering beyond floor-to-ceiling modernist glass, bold expressive brushwork and rich chiaroscuro shadows. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_B_06",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_B_06.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_B_06.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_B_06.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_venue_big_bank.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_venue_big_bank.webp"), "WEBP"),
        ],
        "prompt": (
            "High-tension human-painted heist painting for 'Crack the Big Bank' (3-star fortress bank): a colossal circular brushed-steel and brass bank vault door blown slightly ajar "
            "inside a subterranean marble-and-oxblood fortress chamber, dramatic golden light spilling out from stacked bullion bars inside into smoky midnight-teal shadows, "
            "heavy drill cables and glowing thermal-lance sparks fading on the stone floor. Raw cinema grit, thick impasto oil and ink brushwork. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "obj_B_07",
        "category": "objectives",
        "aspect": "1:1",
        "size": (900, 900),
        "outputs": [
            (os.path.join(ART_OBJ, "obj_B_07.png"), "PNG"),
            (os.path.join(PUB_OBJ, "obj_B_07.webp"), "WEBP"),
            (os.path.join(PUB_ART, "obj_B_07.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_bank_heist.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_bank_heist.webp"), "WEBP"),
        ],
        "prompt": (
            "Explosive human-painted heist scene for 'Vault Breakers' (3 Banks): three masked contemporary heist crew silhouettes dashing down grand rain-slicked granite bank steps "
            "carrying bulging canvas duffel bags toward a idling getaway muscle car with headlights piercing coastal fog, "
            "crimson alarm strobe glow bleeding through tall colonnade windows behind them, loose expressive brushwork, dynamic Dutch angle, neo-noir movie still energy. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },

    # ==================== 4. SURPRISE CITY EVENTS (6) ====================
    {
        "id": "evt_economic_crisis",
        "category": "events",
        "aspect": "4:3",
        "size": (1200, 900),
        "outputs": [
            (os.path.join(ART_RISO, "riso_evt_economic_crisis.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_evt_economic_crisis.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted cinematic street scene for 'Economic Crisis' (desperate recruits flood the streets): "
            "a rain-drenched coastal financial district at gloomy dusk, newspapers and ticker-tape blowing across wet cobblestones outside shuttered limestone bank columns, "
            "a tense crowd of restless hooded young recruits gathering under flickering amber streetlamps and burning steel oil-drums, "
            "dramatic oxblood and deep coastal-slate overcast sky, expressive Disco Elysium painterly brushwork and charcoal linework. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "evt_construction_boom",
        "category": "events",
        "aspect": "4:3",
        "size": (1200, 900),
        "outputs": [
            (os.path.join(ART_RISO, "riso_evt_construction_boom.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_evt_construction_boom.webp"), "WEBP"),
        ],
        "prompt": (
            "Dramatic human-painted architectural panorama for 'Construction Boom': a forest of towering steel cranes and raw concrete modernist high-rises rising across Cartel City "
            "at blazing golden hour, welders' blue-white sparks flying from high scaffolding, warm marigold sunlight hitting freshly poured Barragán-pink and travertine stucco walls, "
            "dust clouds swirling over bulldozed empty city lots. Bold angular impasto strokes, dynamic low-angle perspective. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "evt_negotiation",
        "category": "events",
        "aspect": "4:3",
        "size": (1200, 900),
        "outputs": [
            (os.path.join(ART_RISO, "riso_evt_negotiation.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_evt_negotiation.webp"), "WEBP"),
        ],
        "prompt": (
            "Tense human-painted neo-noir interior for 'Friendly Negotiation': two contemporary rival syndicate lieutenants — a sharp bare-headed Latina negotiator in a dark linen blazer "
            "and a weathered bare-headed North African boss in an open-collar charcoal shirt (STRICTLY NO HATS, NO FEDORAS anywhere in the scene) — seated across a cramped dimly lit coastal cantina booth at midnight, "
            "leaned forward over fanned playing cards, espresso cups, and an ashtray curling thick blue-gray smoke into a single low tungsten pendant beam, "
            "deep teal and oxblood shadows along tiled walls and beaded doorway. Rich characterful hands, gritty graphic-novel ink and gouache. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "evt_season_change",
        "category": "events",
        "aspect": "4:3",
        "size": (1200, 900),
        "outputs": [
            (os.path.join(ART_RISO, "riso_evt_season_change.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_evt_season_change.webp"), "WEBP"),
        ],
        "prompt": (
            "Atmospheric human-painted coastal landscape for 'Change of Season': a sudden tropical monsoon squall sweeping over Cartel City's palm-lined seawall at twilight, "
            "violent wind bending royal palms over crashing turquoise-and-indigo bay waves, bougainvillea petals and swirling autumn-gold leaves whipping past warm glowing harbor streetlamps "
            "and sunlit stucco facades turning stormy slate. Sweeping diagonal dry-brush rain streaks, rich painterly drama. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "evt_weekend",
        "category": "events",
        "aspect": "4:3",
        "size": (1200, 900),
        "outputs": [
            (os.path.join(ART_RISO, "riso_evt_weekend.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_evt_weekend.webp"), "WEBP"),
            (os.path.join(ART_RISO, "riso_city_chaos.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_city_chaos.webp"), "WEBP"),
        ],
        "prompt": (
            "High-energy human-painted midnight chase panorama for 'Cartel Weekend' (everyone repositions all pawns): "
            "a winding coastal cliffside highway overlooking the glowing neon city bay below, sleek vintage muscle cars and motorcycles tearing around a hairpin turn "
            "with blazing amber headlights and smeared crimson taillight trails cutting through humid coastal mist, dramatic motion dry-brush strokes and cinematic chiaroscuro. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "evt_snap_elections",
        "category": "events",
        "aspect": "4:3",
        "size": (1200, 900),
        "outputs": [
            (os.path.join(ART_RISO, "riso_evt_snap_elections.png"), "PNG"),
            (os.path.join(PUB_ART, "riso_evt_snap_elections.webp"), "WEBP"),
        ],
        "prompt": (
            "Dramatic human-painted political-thriller scene for 'Snap Elections': the grand floodlit limestone steps of Cartel City Hall at twilight, "
            "a weathered brass-and-glass ballot box spotlighted in the foreground with a shadowed hand slipping in a heavy cream envelope alongside a tucked fold of bills, "
            "swirling protest banners, camera flashes, and looming modernist columns rising into a bruised bougainvillea-and-indigo sky. Gritty painted cinema tension. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },

    # ==================== 5. 12 UNIQUE BANKS (TIERS 1 -> 2 -> 3) ====================
    {
        "id": "bank_1a",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_1a.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_1a.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted architectural noir scene of 'Corner Credit Union' (Tier 1 neighborhood bank): a weathered sun-baked corner limestone and oxblood-brick branch "
            "on a narrow palm-shaded street at late afternoon, iron window bars, rusted awning, a solitary matte-gray sedan parked outside, deep diagonal street shadows, "
            "warm amber interior teller glow peeking through dusty blinds. Rich gouache and ink brushwork. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_1b",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_1b.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_1b.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted coastal noir scene of 'Harbor Savings' (Tier 1 dockside bank): a salty weathered stone-and-oxblood maritime bank building perched right on a misty wooden wharf, "
            "fishing trawler masts and teal harbor water behind it, brass porthole lamps glowing warm amber in sea fog, wet dock planks reflecting crimson light. "
            "Expressive painterly impasto and raw ink architecture. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_1c",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_1c.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_1c.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted urban noir scene of 'Metro Trust' (Tier 1 midtown bank): a compact 1970s brutalist travertine and dark-oxblood bank wedged beneath an elevated steel transit overpass, "
            "warm dusk sunbeams cutting between concrete pillars, flickering streetlamps, moody rain puddles on asphalt, rich hand-painted gouache texture. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_1d",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_1d.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_1d.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted civic noir scene of 'Municipal Vault' (Tier 1 civic depository): a squat arched sandstone and oxblood-iron civic annex behind a stone courtyard fountain, "
            "heavy riveted bronze doors flanked by flickering wall lanterns, twilight shadows stretching over cracked mosaic pavement, tactile impasto brushwork. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_2a",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_2a.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_2a.webp"), "WEBP"),
        ],
        "prompt": (
            "Dramatic human-painted architectural scene of 'Banco Central' (Tier 2 grand boulevard bank): a commanding colonnaded Latin-modernist bank facade in travertine marble and deep oxblood stone, "
            "soaring fluted pillars backlit by warm golden lobby light at twilight, a broad grand staircase guarded by imposing steel bollards, moody stormy coastal sky behind. "
            "Thick palette-knife architecture and expressive charcoal lines. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_2b",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_2b.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_2b.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted heist-thriller scene of 'Armored Clearinghouse' (Tier 2 fortified depot): a heavy concrete-and-steel cash depot at night, "
            "two bulky armored bullion trucks backed into brightly lit amber loading bays beneath razor-wire walls and sweeping teal searchlights, "
            "diesel exhaust mist catching crimson warning beacons. Raw neo-noir gouache and oil impasto. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_2c",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_2c.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_2c.webp"), "WEBP"),
        ],
        "prompt": (
            "Cinematic human-painted architectural painting of 'Pacific Bullion' (Tier 2 coastal gold exchange): a cantilevered glass-and-oxblood-granite modernist bank "
            "overlooking dark ocean cliffs at sunset, gleaming brass vertical sun-louvers catching molten marigold light, sleek dark sedans lining the wet driveway, "
            "dramatic chiaroscuro clouds and expressive painterly strokes. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_2d",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_2d.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_2d.webp"), "WEBP"),
        ],
        "prompt": (
            "Moody human-painted architectural noir scene of 'Offshore Exchange' (Tier 2 private island bank): a secluded modernist concrete-and-red-marble financial tower "
            "connected by a rain-slicked stone causeway over dark midnight bay water, golden interior office lights reflecting like vertical daggers in the waves, "
            "a private launch moored at the base. Rich gouache glazing and gritty ink texture. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_3a",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_3a.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_3a.webp"), "WEBP"),
        ],
        "prompt": (
            "Monumental human-painted cinema painting of 'Big Bank — Federal Reserve' (Tier 3 apex fortress bank): an awe-inspiring towering Art-Deco and brutalist granite citadel "
            "seen from a dizzying worm's-eye low angle at stormy twilight, colossal oxblood-lit monolithic columns, gilded bronze fortress gates, blinding amber security floodlights "
            "piercing rain mist across a sweeping wet marble plaza. Museum-grade gritty oil impasto and charcoal linework. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_3b",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_3b.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_3b.webp"), "WEBP"),
        ],
        "prompt": (
            "Monumental human-painted architectural painting of 'Big Bank — Sovereign Vault' (Tier 3 apex subterranean vault): a cavernous cathedral-scale circular bank vault rotunda, "
            "a massive multi-ton brass-and-steel geared vault door illuminated by dramatic shafts of crimson and golden light slicing down through a reinforced concrete oculus, "
            "catwalks and shadow-drenched security balconies ringing the abyss. Thick impasto brushwork and deep noir atmosphere. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_3c",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_3c.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_3c.webp"), "WEBP"),
        ],
        "prompt": (
            "Monumental human-painted thriller painting of 'Big Bank — Gold Depository' (Tier 3 apex bullion fortress): a formidable windowless stepped ziggurat fortress of travertine stone "
            "and dark oxblood steel surrounded by floodlit perimeter moats and guard towers at midnight, a blazing golden shaft glowing from its massive armored bullion bay, "
            "storm clouds illuminated from below in amber and deep teal. Expressive oil-knife strokes and raw ink detail. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "bank_3d",
        "category": "banks",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "bank_3d.png"), "PNG"),
            (os.path.join(PUB_VEN, "bank_3d.webp"), "WEBP"),
        ],
        "prompt": (
            "Monumental human-painted neo-noir painting of 'Big Bank — Cartel Treasury' (Tier 3 apex skyline vault): a dramatic black-obsidian and oxblood-copper skyscraper headquarters "
            "crowned with a fortified rooftop helipad glowing under warm amber beacons, dramatic low-angle view through misty coastal twilight with golden penthouse windows "
            "burning high above shadowed city avenues. Gritty painterly impasto and graphic-novel shadow work. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },

    # ==================== 6. 12 UNIQUE CASINOS (TIERS 1 -> 2 -> 3) ====================
    {
        "id": "casino_1a",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_1a.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_1a.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted night painting of 'El Dorado Lounge' (Tier 1 neighborhood gambling parlor): an intimate retro-tropical stucco corner lounge at night, "
            "warm marigold and bougainvillea-pink neon tubes humming above a velvet-curtained entrance, silhouettes of patrons under a striped awning, "
            "wet pavement reflecting glowing magenta light and swaying palm fronds. Rich painterly gouache and ink crosshatching. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_1b",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_1b.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_1b.webp"), "WEBP"),
        ],
        "prompt": (
            "Moody human-painted noir interior of 'Velvet Dice Club' (Tier 1 underground craps hall): a smoky subterranean velvet-and-mahogany gambling den lit by low brass pool-table shades, "
            "crimson dice mid-tumble across worn teal baize felt surrounded by weathered hands, whiskey glasses, and floating cigarette haze, "
            "bougainvillea neon bleeding down concrete basement stairs. Thick impasto brushwork and gritty soul. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_1c",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_1c.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_1c.webp"), "WEBP"),
        ],
        "prompt": (
            "Gritty human-painted night exterior of 'Neon Roulette' (Tier 1 alley casino): a narrow mid-century glass-block storefront glowing electric bougainvillea-pink and coastal-turquoise "
            "in a rain-slicked backstreet, a stylized spinning neon wheel motif above the curved chrome marquee, steam rising from a street grate in deep midnight shadows. "
            "Expressive oil-pastel and gouache brushwork. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_1d",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_1d.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_1d.webp"), "WEBP"),
        ],
        "prompt": (
            "Atmosphere-soaked human-painted noir scene of 'Midnight Poker Den' (Tier 1 backroom club): a dim second-story shuttered balcony room above a coastal plaza, "
            "green-shaded banker's lamp casting harsh golden light onto a circular poker table littered with clay chips, fanned cards, and curling cigar smoke, "
            "four intense bare-headed contemporary syndicate players in open-collar linen and silk shirts (STRICTLY NO HATS, NO FEDORAS anywhere in the room) framed by deep teal night air through louvered French doors. Rich painterly grit. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_2a",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_2a.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_2a.webp"), "WEBP"),
        ],
        "prompt": (
            "Glamorous gritty human-painted architectural nightscape of 'Grand Mirage Palace' (Tier 2 resort casino): a sweeping curved Art-Deco coastal palace "
            "wrapped in glowing bougainvillea-pink and warm gold uplighting, illuminated turquoise reflecting pool out front mirroring towering palms and a dramatic grand portico, "
            "vintage convertibles arriving under humid twilight sky. Rich gouache and palette-knife reflections. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_2b",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_2b.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_2b.webp"), "WEBP"),
        ],
        "prompt": (
            "Striking human-painted architectural scene of 'Aztec Crown Resort' (Tier 2 modernist casino): a bold stepped pre-Columbian meets Luis Barragán brutalist resort tower "
            "in warm ochre stone, crimson accents, and glowing magenta-pink terraced waterfalls cascading down dark slate steps at dusk, "
            "flaming brass braziers flanking the grand entrance. Expressive painterly texture and dramatic chiaroscuro. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_2c",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_2c.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_2c.webp"), "WEBP"),
        ],
        "prompt": (
            "Atmospheric human-painted night painting of 'La Santa Royale' (Tier 2 grand promenade casino): a baroque-modernist sandstone casino villa "
            "with tall arched colonnades bathed in dramatic bougainvillea-magenta and golden chandelier spill, wet cobblestone forecourt glittering under warm sodium lamps, "
            "dark velvet banners swaying in the coastal breeze. Lush oil impasto and ink linework. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_2d",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_2d.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_2d.webp"), "WEBP"),
        ],
        "prompt": (
            "Vibrant gritty human-painted tropical noir scene of 'Golden Flamingo' (Tier 2 bayside casino): a sleek 1960s Googie-modernist cantilevered bayside casino "
            "with a glowing marigold-and-pink sculptural flamingo silhouette towering beside a backlit turquoise pool terrace, moody twilight sky over the harbor, "
            "dramatic painted water ripples and smoky glamour. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_3a",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_3a.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_3a.webp"), "WEBP"),
        ],
        "prompt": (
            "Monumental human-painted nightscape of 'Big Jack — Imperial Strip' (Tier 3 apex mega-casino): twin soaring Art-Deco modernist casino skyscrapers "
            "linked by an illuminated glass skybridge over Plaza Central, criss-crossing golden and bougainvillea-pink searchlights cutting through humid coastal night mist, "
            "a colossal glowing velvet-and-brass marquee towering over rain-slicked avenues. Epic cinema scale, gritty oil impasto and ink brushwork. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_3b",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_3b.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_3b.webp"), "WEBP"),
        ],
        "prompt": (
            "Monumental human-painted night painting of 'Big Jack — Diamond Bellagio' (Tier 3 apex waterfront casino): a palatial faceted glass-and-travertine resort rising behind "
            "soaring choreographed illuminated fountains erupting in glowing gold, turquoise, and bougainvillea-magenta arcs across a vast midnight lagoon, "
            "dramatic mist and sparkling wet reflections painted in bold expressive palette-knife strokes. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_3c",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_3c.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_3c.webp"), "WEBP"),
        ],
        "prompt": (
            "Monumental human-painted neo-noir vista of 'Big Jack — Syndicate Penthouse' (Tier 3 apex sky-casino): a cantilevered glass-and-bronze rooftop infinity-pool casino "
            "perched atop Cartel City's tallest tower at midnight, glowing warm amber chandeliers inside overlooking the vast neon-lit coastal bay far below, "
            "a dark helicopter banking past in swirling mist. Gritty cinematic gouache and oil impasto. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
    {
        "id": "casino_3d",
        "category": "casinos",
        "aspect": "1:1",
        "size": (768, 768),
        "outputs": [
            (os.path.join(ART_VEN, "casino_3d.png"), "PNG"),
            (os.path.join(PUB_VEN, "casino_3d.webp"), "WEBP"),
        ],
        "prompt": (
            "Monumental human-painted architectural fantasy-noir of 'Big Jack — High Roller Citadel' (Tier 3 apex grand casino): an extraordinary terraced coastal fortress-palace "
            "carved into dark cliffside rock above the crashing midnight sea, blazing with bougainvillea-pink neon arches, gilded Art-Deco crown spires, and golden waterfall terraces "
            "visible from luxury yachts anchored in the turquoise bay below. Thick expressive impasto brushwork and raw cinema drama. "
            + SCENE_RULE + " " + STYLE_CORE
        ),
    },
]


def call_nb3(prompt: str, aspect: str = "1:1", retries: int = 3):
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set in environment.")

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "modalities": ["image", "text"],
        "image_config": {"aspect_ratio": aspect},
    }
    data = json.dumps(payload).encode("utf-8")

    last_err = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(
            API_URL,
            data=data,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/JbGrossetti/cartel-city",
                "X-Title": "Cartel City Art Overhaul NB3",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=140) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            msg = body["choices"][0]["message"]
            cost = float(body.get("usage", {}).get("cost") or 0.0)
            img_b64 = None
            if msg.get("images"):
                url = msg["images"][0]["image_url"]["url"]
                img_b64 = url.split(",", 1)[1] if "," in url else url
            elif isinstance(msg.get("content"), list):
                for part in msg["content"]:
                    if part.get("type") == "image_url":
                        url = part["image_url"]["url"]
                        img_b64 = url.split(",", 1)[1] if "," in url else url
                        break
            if not img_b64:
                raise RuntimeError(f"No image returned in response: {str(body)[:300]}")
            return Image.open(io.BytesIO(base64.b64decode(img_b64))).convert("RGB"), cost
        except Exception as e:
            last_err = e
            wait = 2.5 * attempt
            print(f"  [retry {attempt}/{retries}] error: {e} — sleeping {wait:.1f}s", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"NB3 generation failed after {retries} retries: {last_err}")


def save_outputs(im: Image.Image, item: dict):
    os.makedirs(RAW_DIR, exist_ok=True)
    raw_path = os.path.join(RAW_DIR, f"{item['id']}.png")
    im.save(raw_path, optimize=True)

    tw, th = item["size"]
    # Clean fit matching exact target ratio without distorting subjects
    fitted = ImageOps.fit(im, (tw, th), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    for out_path, fmt in item["outputs"]:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        if fmt == "WEBP":
            fitted.save(out_path, "WEBP", quality=88, method=6)
        else:
            fitted.save(out_path, "PNG", optimize=True)


def process_item(item: dict, force: bool = False):
    raw_path = os.path.join(RAW_DIR, f"{item['id']}.png")
    if not force and os.path.exists(raw_path):
        im = Image.open(raw_path).convert("RGB")
        save_outputs(im, item)
        return item["id"], 0.0, True

    t0 = time.time()
    im, cost = call_nb3(item["prompt"], aspect=item["aspect"])
    save_outputs(im, item)
    dt = time.time() - t0
    print(f"  [NB3 OK] {item['id']:22s} {im.size} -> {item['size']}  ${cost:.4f}  ({dt:.1f}s)", flush=True)
    return item["id"], cost, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true", help="Generate 4 representative pilot artworks first")
    ap.add_argument("--category", default="all", help="cover|roles|objectives|events|banks|casinos|all")
    ap.add_argument("--ids", default="", help="Comma-separated specific IDs to generate")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--force", action="store_true", help="Regenerate even if cached in assets/art_nb3_raw")
    args = ap.parse_args()

    if args.pilot:
        pilot_ids = {"cover", "role_mayor", "evt_economic_crisis", "bank_3a"}
        selected = [it for it in ITEMS if it["id"] in pilot_ids]
    elif args.ids:
        want = {x.strip() for x in args.ids.split(",") if x.strip()}
        selected = [it for it in ITEMS if it["id"] in want]
    elif args.category != "all":
        selected = [it for it in ITEMS if it["category"] == args.category]
    else:
        selected = ITEMS

    print(f"=== Nano Banana 3 ({MODEL}) Art Generation: {len(selected)} item(s), workers={args.workers} ===", flush=True)
    total_cost = 0.0
    t_start = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(process_item, it, args.force) for it in selected]
        for fut in concurrent.futures.as_completed(futs):
            item_id, cost, cached = fut.result()
            total_cost += cost
            if cached:
                print(f"  [CACHED] {item_id}", flush=True)

    print(f"=== DONE: {len(selected)} artworks in {time.time() - t_start:.1f}s | Batch cost: ${total_cost:.4f} ===", flush=True)


if __name__ == "__main__":
    main()
