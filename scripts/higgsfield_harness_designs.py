"""Generate Dubai-io harness/expansion design concepts with the Higgsfield CLI (gpt_image_2_5, flare).

Run from anywhere: python3 scripts/higgsfield_harness_designs.py
Outputs PNGs to design/09-12-2026/higgsfield/; raw CLI JSON goes to a temp dir (not the repo).
First set: 9 Dec 2026, ~2.25 credits per image. Edit JOBS/STYLE to regenerate.
"""
import json, re, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "design" / "09-12-2026" / "higgsfield"
RAW = Path(tempfile.gettempdir()) / "higgsfield_raw"
OUT.mkdir(parents=True, exist_ok=True); RAW.mkdir(parents=True, exist_ok=True)

STYLE = (" Flat modern 2026 desktop product UI screenshot, 16:9, crisp legible text, flat surfaces with hairline 1px borders, "
         "absolutely no drop shadows, generous whitespace, strict 8px grid, premium craft like Linear and Claude desktop apps. "
         "No real brand logos, no government emblems, no cyan, no teal, no turquoise anywhere.")

TODAY = ("Desktop dashboard 'Today' screen of a personal AI assistant app for Dubai residents. Left rail nav: Today (active), Assistant, Memory, Workspace, then Notifications and Quick actions. "
         "Center: greeting 'Good morning' with date 'Wed 9 Dec · Dubai 24°', a hero 'Your morning brief — 6 things I noticed for you' card, category pills (All, Work, Learning, Gaming, Home & money, Travel), "
         "then a 2-column feed of cards: 'Your game's new season patch is live — 3 changes to your main role', 'New open-source agent framework released — matches your Projects notebook', "
         "'Electricity & water bill due Thu · AED 412 est.', 'Fine appeal — Waiting for reply · sent 3 Dec', 'Team sync 10:00 · Business Bay', "
         "and a card 'I noticed you've been watching motorsport onboard videos — more of this?' with Confirm / Not really buttons. "
         "Right drawer 'Why am I seeing this?' with Because rows (Mail · 2 messages, Calendar · Thu 10:00, Watch history · 6 videos this week) and actions Remind me · Not interested · Lower. "
         "A compact 'What I understand about you' summary card. Small 'Demo data' pill in the header. ")

JOBS = {
 "01_today_ivory": TODAY + "Visual direction IVORY: warm white #FAF8F5 background, pure white cards, near-black ink #1A1A1A, a single muted sand-gold accent #B08A4E, 16px radius, refined sans UI with small elegant serif headings, calm premium feel.",
 "02_today_graphite": TODAY + "Visual direction GRAPHITE LIGHT: cool light grey #F4F4F5 background, white panels, crisp ink #0F0F12, single deep indigo accent #4B3FD8, dense precise layout, 10px radius, Inter-style sans, Linear-like.",
 "03_today_paper": TODAY + "Visual direction PAPER: off-white paper #F6F3EE background, large editorial serif display headlines, sans UI text, black ink, a single vermillion coral accent #E2553A, magazine news-feed feel with image thumbnails on cards.",
 "04_memory_notebooks": ("Desktop 'Memory' screen of a personal AI assistant, notebook style. Left list of notebooks with fact counts: Career 42, Projects 37, Learning 21, Gaming 18, Travel 9, Home & money 14, People 26. "
     "Center: notebook page 'Gaming' with a short summary paragraph, a section 'You told me' with 2 fact rows, a section 'I noticed' with 3 hypothesis rows each showing confidence and buttons Confirm · Edit · Not true · Lower, "
     "and a 'Sources' list with timestamps (Watch history, Browser history, Chat export). Right panel 'Generate from this notebook': Briefing, FAQ, Timeline, Mind map tiles. "
     "Ivory direction: warm white #FAF8F5, white panels, near-black ink, sand-gold accent #B08A4E."),
 "05_workspace_grab": ("Desktop IDE 'Workspace' of a personal AI assistant that builds apps by grabbing pre-made shells. Three panes. Left chat: user message in a tinted box 'Build me an ordering app for my coffee shop in JLT', "
     "assistant plain-text steps 'Searched 87 shells · picked 6 · filling slots'. Center: live phone preview of a coffee ordering app being assembled, header and menu grid already placed, a 'cart sheet' section sliding into a dashed drop target. "
     "Right top: 'Shell library' search results as cards with monospace ids shop_142_ios_modern, nav_017_drawer_minimal, menu_grid_054, cart_031_sheet, checkout_018_wallet, each with match % and a 'grabbed' check. "
     "Right bottom: monospace JSON payload panel: { \"shell\": \"shop_142_ios_modern\", \"slots\": { \"hamburger_menu\": \"nav_017_drawer_minimal\", \"cart\": { \"shell\": \"cart_031_sheet\", \"add_quantity\": { \"control\": \"stepper_add_sub_icon\" } }, \"theme\": { \"primary\": \"#4B3FD8\", \"radius\": 16 } } } with the current line highlighted. "
     "Top step rail: Search · Pick · Plug · Fill · Color · Write gaps · Test, with Fill active. Bottom status strip: '6 shells reused · 214 files copied · 38 lines written · tests 11 passed · 1 pending'. "
     "Graphite light palette with indigo #4B3FD8 accent."),
 "06_workspace_recolor": ("Desktop IDE preview strip showing the SAME coffee ordering app three times side by side, recolored and re-fonted in place by theme slots. Above each phone a small monospace JSON diff: "
     "\"primary\": \"#4B3FD8\", then \"#E2553A\", then \"#B08A4E\", plus font and radius changes. Identical layout, different skin. Caption 'Coloring in place — same shells, new slots'. Light neutral IDE chrome, indigo accent."),
 "07_shell_registry": ("Desktop 'Shell registry' browser: header '87 curated shells' with search box and kind chips (App shells, Nav, Hero, Grid, Cart, Checkout, Auth, Profile, Chat, Swipe deck, Dashboard). "
     "Grid of 24 small cards, each a clean wireframe thumbnail with monospace id (e.g. cart_031_sheet, auth_009_otp, swipe_deck_007), platform tag iOS / Android / Web, slots count, version v1.4, 'tests 12 ✓'. "
     "Right side panel for the selected shell showing its slot schema as monospace JSON and 'Used in 12 projects'. Graphite light palette with indigo accent."),
 "08_harness_levels": ("Clean product architecture slide for a personal AI assistant harness. Three horizontal bands: INGEST (Mail, Calendar, Watch history, Browser history, Chat exports, IDE sessions → parse, extract, link, provenance), "
     "KNOWLEDGE (fact → note → notebooks by topic, person, project → life themes → 'What I understand about you'), OUTPUTS (Today card, Notebook brief, Task follow-through, App from shells). "
     "Under them a thin policy rail: Retrieve first → Typed slots → Verify → Honest status. Title 'One harness, templates at every level'. Ivory background, near-black ink, sand-gold accent, flat line icons."),
}

def run(name):
    cmd = ["higgsfield", "generate", "create", "gpt_image_2_5", "--prompt", JOBS[name] + STYLE,
           "--aspect_ratio", "16:9", "--quality", "high", "--resolution", "2k", "--variant", "flare",
           "--wait", "--wait-timeout", "10m", "--json"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    (RAW / f"{name}.json").write_text(p.stdout + "\n--stderr--\n" + p.stderr)
    m = re.findall(r'"result_url"\s*:\s*"([^"]+)"', p.stdout) or re.findall(r'https://\S+?\.(?:png|jpe?g|webp)', p.stdout)
    if not m:
        return f"{name}: FAILED rc={p.returncode} {p.stderr.strip()[:200]}"
    url = m[0]; ext = url.split("?")[0].rsplit(".", 1)[-1][:4]
    dst = OUT / f"{name}.{ext}"
    urllib.request.urlretrieve(url, dst)
    return f"{name}: {dst}"

with ThreadPoolExecutor(8) as ex:
    for r in ex.map(run, JOBS):
        print(r, flush=True)
