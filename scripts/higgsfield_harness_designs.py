"""Generate Dubai-io harness/expansion design concepts with the Higgsfield CLI (gpt_image_2_5, flare).

Run from anywhere: python3 scripts/higgsfield_harness_designs.py [round1|round2|round2fix]
Outputs PNGs to design/09-12-2026/higgsfield/; raw CLI JSON goes to a temp dir (not the repo).
First set: 9 Dec 2026, ~2.25 credits per image. Edit JOBS/STYLE to regenerate.
"""
import json, re, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SET = sys.argv[1] if len(sys.argv) > 1 else "round1"
OUT = Path(__file__).resolve().parents[1] / "design" / "09-12-2026" / {"round1": "higgsfield", "round2": "round2", "round2fix": "round2", "round3": "round3"}[SET]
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


# Round 2 (9 Dec, later): iOS-modern like the Claude/ChatGPT desktop apps; fixes the review in
# docs/plan/personal/architecture.md §15.3 (synthetic user, no brand or government marks, honest statuses).
STYLE2 = (" Modern 2026 macOS desktop app UI screenshot in the style of the Claude and ChatGPT desktop apps: iOS-modern, calm neutral light greys and white, "
          "SF-style system font, left sidebar with recent sessions, centered content column, optional right inspector, subtle 1px separators, 12px rounded corners, "
          "absolutely no drop shadows, generous whitespace, crisp legible English text, 16:9. Synthetic demo user named Karim shown as an initials avatar (no real face photo). "
          "A small 'Demo data' pill in the header. No real brand logos or product names, no government emblems or logos, no flags, no religious symbols, no city skyline banners.")
JOBS2 = {
 "r2_01_today": ("Desktop 'Today' screen of a personal AI assistant for Dubai residents. Sidebar: New task, Today (active), Assistant, Memory, Workspace, Skills, Sources. "
     "Header 'Wed 9 Dec' and 'Good morning, Karim', a composer 'Ask or delegate anything…'. A 'Needs you' row with two items: 'Approval needed — Fine appeal inquiry: draft ready' and 'Car insurance renews in 5 days'. "
     "Then a 2-column feed of compact cards with small neutral illustrations: 'Your game's new season patch is live — 3 changes to your main role', 'New open-source agent framework matches your Projects notebook', "
     "'Electricity and water bill due Thu · AED 412 estimate', 'Team sync 10:00 · Business Bay', and a card 'I noticed you watched motorsport videos this week — more of this?' with buttons Confirm and Not really. "
     "Right inspector 'Why this appeared' with rows 'Mail · 2 messages', 'Calendar · Thu 10:00', 'Watch history · 6 videos this week' and buttons Useful, Not interested, Lower."),
 "r2_02_status_bar": ("A macOS desktop with an abstract soft gradient wallpaper. Just below the menu bar at top centre, a small black rounded pill reading 'Next: Car insurance · 5 days'. "
     "Next to it the same pill expanded into a compact panel: 'Next deadline — Car insurance renews Mon 14 Dec', 'Today's Dots — 3 new', 'Running — Fine appeal: waiting for your approval' with a Review button, and 'Quiet hours 22:00–07:00'. "
     "A smaller inset at bottom right shows the same pill floating above a Windows 11 taskbar. Caption text 'Desktop status bar'. Minimal, elegant, iOS-modern."),
 "r2_03_task_honest": ("Desktop Assistant session. A tinted user message box: 'I got a parking fine I think is wrong. Can you help me appeal?'. The assistant replies in plain text with a short plan: "
     "'Found the fine notice in Mail (1 message)' with a check, 'Drafted an inquiry' with a check, 'Send — needs your approval', 'Track the reply'. "
     "Below it a white approval card listing exactly what will be sent: 'To: customer-service address from the fine notice', 'Subject: Request to review fine', a short body preview, attachments 'fine_notice.pdf' and 'photo.jpg', buttons 'Send inquiry' and 'Edit'. "
     "Right inspector 'Task' with a vertical timeline: Request received, Information gathered, Draft ready, 'Awaiting your approval' highlighted as current, then a greyed 'Waiting for reply'. A status chip 'Awaiting approval'. No success or confirmed state anywhere."),
 "r2_04_personal_tool": ("Desktop Workspace in a simple resident view, not a code editor: tabs Plan, Preview, Review. Left chat: user asks 'Track my renewals'. "
     "Plan list: 'Use a tested tracker template' with a check, 'Fill from your memory: Emirates ID — expires 15 Mar 2027 (You told me), Car registration — 10 Jan 2027 (from Mail), Car insurance — 14 Dec 2026 (from Mail)', 'Add a reminder 7 days before each'. "
     "Centre: live preview of a clean 'Renewals' tracker app with three rows and coloured due-date chips. Right 'Review' panel titled 'Allow these changes?' listing 'Create a renewals tracker (3 files)', 'Save 3 items from memory', 'Checks: 3 of 3 passed', with buttons Allow and Not now."),
 "r2_05_memory": ("Desktop 'Memory' screen. Left list of seven notebooks with counts: Career, Learning, Projects, People, Events, Home & money, Travel. "
     "Centre: the 'Home & money' notebook with a short summary, a section 'You told me' with two fact rows each with a small source chip, and a section 'I noticed' with three guess rows, each showing confidence (low or medium), an evidence count, and buttons Confirm, Edit, Not true, Lower. "
     "Right panel 'Sources' with timestamped rows (Mail, Calendar, Chat export). Calm, readable, iOS-modern."),
 "r2_06_sources": ("Desktop 'Sources & privacy' screen with simple generic icons only. Rows: 'Mail — read-only · connected · last sync 08:10', 'Calendar — connected · last sync 08:10', "
     "'Chat export — manual import · 57 weeks · voice and media not read', 'Watch history — imported file · 2 Dec', 'Browser history — this computer only · selected sites', "
     "'Work chat — available as a skill · not connected'. Each row with a toggle or a Manage button. Right panel 'What I remember' with actions Lower, Export, and 'Delete my data'."),
 "r2_07_business_skills": ("Desktop 'Skills' screen of the same personal assistant, split into two sections 'Personal' and 'For your business'. Cards: 'Freelance invoices from Mail → tracker', 'Weekly work-chat digest', "
     "'Client follow-up reminders', 'Receipts to an expense sheet', 'Bill due dates to calendar'. Each card shows small input chips (Mail, Calendar, Work chat) and a badge 'Asks before sending'. "
     "A selected skill opens a right panel with its steps and the exact permissions it needs. Generic icons only."),
 "r2_08_iphone": ("Two iPhone screens side by side on a light neutral canvas, iOS-modern like a modern AI chat app on iPhone. Left phone: 'Today' with a 'Needs you' row and three compact Dots cards. "
     "Right phone: a chat where the assistant shows a white approval card 'Send inquiry?' with the exact recipient, subject and attachments and buttons Send and Edit. Synthetic user Karim, initials avatar."),
}

# Round 2 fixes (9 Dec): weekday, AED + 2026, skill sections, true iPhone layout.
STYLE_PHONE = (" Modern 2026 iPhone app UI, iOS-modern like a modern AI chat app on iPhone: single-column layout, large title, bottom tab bar, "
               "SF-style system font, calm neutral light greys and white, 1px separators, rounded cards, absolutely no drop shadows, crisp legible English text. "
               "Synthetic demo user named Karim shown as an initials avatar. A small 'Demo data' pill. No real brand logos, no government emblems, no flags, no religious symbols.")
JOBS2_FIX = {
 "r2_02b_status_bar": ("A macOS desktop over an abstract soft gradient wallpaper, no app window open. The menu bar clock reads 'Wed 9 Dec 10:24'. Just below the menu bar at top centre, "
     "floating over the wallpaper, a small black rounded pill reading 'Next: Car insurance · 5 days'. Beside it the same pill expanded into a compact panel with rows: "
     "'Next deadline — Car insurance renews Mon 14 Dec', 'Today's Dots — 3 new', 'Running — Fine appeal: waiting for your approval' with a Review button, and 'Quiet hours 22:00–07:00'. "
     "A smaller inset at bottom right shows the same pill floating above a plain Windows-style taskbar with generic icons and the clock 'Wed 9 Dec'. Caption 'Desktop status bar'."),
 "r2_05b_memory": ("Desktop 'Memory' screen. Left list of seven notebooks with counts: Career 42, Learning 28, Projects 36, People 24, Events 18, Home & money 33, Travel 21. "
     "Centre: the 'Home & money' notebook with a one-paragraph summary. Section 'You told me' with two fact rows, each with a chip 'You said in chat · 2 Dec 2026': "
     "'You rent your apartment for AED 7,000 a month' and 'You are saving AED 90,000 for a home deposit'. Section 'I noticed' with three guess rows, each with confidence Low or Medium, "
     "a line 'Seen on 2 separate days' and buttons Confirm, Edit, Not true, Lower: 'You may be spending more on food delivery than you intend', "
     "'You may want to compare car insurance quotes before 14 Dec', 'Your electricity and water bill rose in November'. "
     "Right panel 'Sources' with rows dated Nov–Dec 2026 (Mail, Calendar, Chat export), all amounts in AED."),
 "r2_07b_business_skills": ("Desktop 'Skills' screen of a personal assistant with two sections. Section 'Personal': cards 'Bill due dates to calendar' and 'Receipts to an expense sheet'. "
     "Section 'For your business': cards 'Freelance invoices from Mail → tracker', 'Weekly work-chat digest', 'Client follow-up reminders'. "
     "Each card shows small input chips (Mail, Calendar, Work chat, Tracker) and a badge 'Asks before sending'. The selected card 'Freelance invoices from Mail → tracker' "
     "opens a right panel with 4 numbered steps and 'Required permissions': 'Read your mail (read-only)' and 'Add rows to your tracker'. Generic icons only."),
 "r2_08b_iphone": ("Two iPhone screens side by side on a light neutral canvas, each a true iPhone layout with a bottom tab bar (Today, Chat, Memory, Skills) and no sidebar. "
     "Left phone: large title 'Today', a 'Needs you' card 'Fine appeal — draft ready, needs your approval', then three Dots cards: 'Car insurance renews in 5 days', "
     "'Electricity and water bill due Thu · AED 412 estimate', 'Your game's new season patch is live'. "
     "Right phone: a chat; a tinted user bubble 'Help me appeal my parking fine'; the assistant's plain-text reply; a white approval card 'Send inquiry?' with "
     "'To: customer-service address from the fine notice', 'Subject: Request to review fine', attachments 'fine_notice.pdf' and 'photo.jpg', and buttons Send and Edit."),
}

# Round 3 (9 Dec): simple start screen like a modern AI chat app; the harness is opt-in from a small menu.
BASE3 = ("Desktop app start screen of a personal AI assistant named Dubai-io, extremely simple, like a modern AI chat app's empty new-chat page. "
         "Narrow left sidebar: 'New chat', 'Search', then 'Today' and 'Memory', then a short 'Recent' list of 5 chat titles, and at the bottom an initials avatar 'K' for synthetic user Karim with a small 'Demo data' pill. "
         "Centre of the window, vertically centred: a one-line greeting 'Good morning, Karim' and below it one large rounded composer box with placeholder 'Ask anything', "
         "a '+' attach button and a mic button inside it on the left, a round send button on the right, and a small mode pill inside the composer reading 'Chat'. "
         "Under the composer four small subtle suggestion chips: 'What's due this week?', 'Summarise my mail', 'Plan my weekend', 'Track my renewals'. Nothing else on the page: no cards, no dashboard, lots of empty space. ")
OPEN3 = ("The mode pill inside the composer is clicked and shows a small dropdown menu with three items, each with a one-line description: "
         "'Chat — answers and quick help' (selected), 'Task — I do it, you approve each step', 'Build — make a small tool from your data'. ")
LIGHT3 = "LIGHT MODE: white background, very light grey sidebar, near-black text, one restrained blue accent for the send button. "
DARK3 = "DARK MODE: near-black #1E1E1E background, slightly lighter charcoal sidebar, soft white text, one restrained blue accent for the send button. "
STYLE3 = (" macOS window, iOS-modern, SF-style system font, calm and minimal, 1px separators, rounded 14px composer, absolutely no drop shadows, crisp legible English text, 16:9. "
          "No real brand logos or product names, no government emblems, no flags, no religious symbols, no city skyline.")
JOBS3 = {
 "r3_01_start_light": BASE3 + LIGHT3,
 "r3_02_start_dark": BASE3 + DARK3,
 "r3_03_menu_light": BASE3 + OPEN3 + LIGHT3,
 "r3_04_menu_dark": BASE3 + OPEN3 + DARK3,
}
SETS = {"round1": (JOBS, STYLE), "round2": (JOBS2, STYLE2), "round2fix": (JOBS2_FIX, STYLE2), "round3": (JOBS3, STYLE3)}

ACTIVE_JOBS, ACTIVE_STYLE = SETS[SET]

def run(name):
    cmd = ["higgsfield", "generate", "create", "gpt_image_2_5", "--prompt", ACTIVE_JOBS[name] + (STYLE_PHONE if "iphone" in name else ACTIVE_STYLE),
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
    for r in ex.map(run, ACTIVE_JOBS):
        print(r, flush=True)
