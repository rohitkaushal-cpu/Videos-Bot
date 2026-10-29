"""
Build the Edit Decision List from transcription timestamps.

Input:  work/src_words.json  (faster-whisper word-level timestamps)
Output: work/edl.json        (source→output segment map for final.py)
        film/timeline.json   (output-time overlay schedule for index.html)

Source structure (from E3259.MOV transcription):
  Take 1: 12.74s–73.86s  → hook + problem + 5 protocol cards
  Take 2: 111.92s–212.19s → roadmap proof + Juniper + ACP/UCP + SDK CTA
  B-roll: gemini_generated_video_37354918.mp4 (10s at card-rails moment)

The output video is ~154s (2:34), matching the team's edit target.
"""
import json, pathlib, math

ROOT = pathlib.Path(__file__).parent
WORDS_F   = ROOT / 'work' / 'src_words.json'
EDL_F     = ROOT / 'work' / 'edl.json'
TL_F      = ROOT / 'film' / 'timeline.json'
BROLL_F   = pathlib.Path(r'E:\Videos\Ankit Bhatia\Vid 2 Raw Data\gemini_generated_video_37354918.mp4')
SRC_VIDEO = pathlib.Path(r'E:\Videos\Ankit Bhatia\Vid 2 Raw Data\IMG_E3259.MOV')

words = json.loads(WORDS_F.read_text())

# ── helpers ────────────────────────────────────────────────────────────────────
def find_word(target, start_after=0.0, fallback=None):
    """Find first occurrence of target word (case-insensitive) after start_after."""
    for w in words:
        if w['start'] >= start_after and w['word'].strip('.,!?').lower() == target.lower():
            return w['start']
    return fallback

def segment_end(start_src, duration_hint=None):
    """Find end of spoken content starting near start_src."""
    in_seg = [w for w in words if w['start'] >= start_src]
    if not in_seg:
        return start_src + (duration_hint or 3.0)
    # find next long silence (>0.6s gap) after start
    prev_end = in_seg[0]['end']
    for w in in_seg[1:]:
        gap = w['start'] - prev_end
        if gap > 0.65:
            return prev_end
        prev_end = w['end']
    return prev_end

# ── source segment boundaries (from transcription analysis) ──────────────────
# Take 1 key timestamps (source time in E3259):
T1_HOOK_S       = 12.74   # "Today"
T1_HOOK_E       = 19.32   # "it will."
T1_CANNOTPAY_S  = 20.04   # "But"
T1_CANNOTPAY_E  = 27.28   # "nor in [fiat]."  (whisper said "beer" = "fiat")
T1_STOPS_S      = 25.74   # "It will stop" — but we use beat card here instead
T1_INFRA_S      = 28.89   # "And that"
T1_INFRA_E      = 32.31   # "infrastructure problem."
T1_RAILS_S      = 32.93   # "So agents"
T1_RAILS_E      = 40.35   # "to transact."
T1_ABSTRAXN_S   = 41.01   # "So that's"
T1_ABSTRAXN_E   = 47.29   # "five things."
T1_CARD1_S      = 47.69   # "One,"
T1_CARD1_E      = 50.69   # "move funds."
T1_CARD2_S      = 51.37   # "And identity"
T1_CARD2_E      = 57.15   # "they spend."
T1_CARD3_S      = 57.65   # "A discovery"
T1_CARD3_E      = 61.91   # "over MCP."
T1_CARD4_S      = 61.91   # "And a payment"
T1_CARD4_E      = 68.16   # "or MPP."
T1_CARD5_S      = 68.42   # "And finally"
T1_CARD5_E      = 73.86   # "web3 style."

# Take 2 key timestamps (source time in E3259):
T2_ROADMAP_S    = 111.92  # "This is not a roadmap."
T2_ROADMAP_E    = 124.99  # "shape of agentic commerce."
T2_200M_S       = 125.65  # "So close to 200 million"
T2_200M_E       = 134.42  # "polygon ecosystem."
T2_CENTS_S      = 135.08  # "And almost all"
T2_CENTS_E      = 148.31  # "sub-cents or cents."
# Note: 149-170 = Ankit's retake commentary, skip
T2_JUNIPER_S    = 171.39  # "As it's very early, Juniper Research"
T2_JUNIPER_E    = 181.59  # "by 2030."
T2_ACP_S        = 182.53  # "And we are also adding"
T2_ACP_E        = 196.43  # "once the release is done."
T2_SDK_S        = 197.53  # "So agents should not"
T2_SDK_E        = 212.19  # "just one integration."

# ── output timeline (output seconds) ─────────────────────────────────────────
# We build the output by accumulating output time.
# Overlay-only segments (intro, beats, stats) have no source.
# Camera segments map source ranges to output.

# Output segments are:
#  type: 'cam'    → camera from SRC_VIDEO
#  type: 'broll'  → from BROLL_F
#  type: 'overlay'→ rendered overlay only (no video behind camera)

out_t = 0.0
edl   = []  # edit decision list: {out_start, out_end, type, src?, src_start?, src_end?, scene}
tl    = []  # timeline for overlay: {t, dur, <scene data>}

def add_overlay(dur, scene_data):
    global out_t
    edl.append({'out_start': round(out_t,3), 'out_end': round(out_t+dur,3),
                 'type':'overlay', 'scene': scene_data.get('scene','')})
    tl.append({**scene_data, 't': round(out_t,3), 'dur': round(dur,3)})
    out_t += dur

def add_cam(src_start, src_end, scene_data):
    global out_t
    dur = src_end - src_start
    edl.append({'out_start': round(out_t,3), 'out_end': round(out_t+dur,3),
                 'type':'cam', 'src': str(SRC_VIDEO),
                 'src_start': round(src_start,3), 'src_end': round(src_end,3),
                 'scene': scene_data.get('scene','')})
    tl.append({**scene_data, 't': round(out_t,3), 'dur': round(dur,3)})
    out_t += dur

def add_broll(src_file, src_start, src_end, scene_data):
    global out_t
    dur = src_end - src_start
    edl.append({'out_start': round(out_t,3), 'out_end': round(out_t+dur,3),
                 'type':'broll', 'src': str(src_file),
                 'src_start': round(src_start,3), 'src_end': round(src_end,3),
                 'scene': scene_data.get('scene','')})
    tl.append({**scene_data, 't': round(out_t,3), 'dur': round(dur,3)})
    out_t += dur

# ── SCENE 01: Intro (overlay, 4s) ────────────────────────────────────────────
add_overlay(4.0, {
    'scene':'01-intro', 'type':'end',  # reuse end-card style but with intro content
    'beatText':'', 'beatSub':'',
    # Special: uses a custom "intro" type handled by final.py as brand-card
})

# ── SCENE 02: Hook camera (7s) ───────────────────────────────────────────────
add_cam(T1_HOOK_S, T1_HOOK_E + 0.4, {
    'scene':'02-hook', 'type':'cam',
    'caption':'Today if you ask Claude or ChatGPT to find you the cafe serving the best coffee in the city, it will.',
})

# ── SCENE 03: Cannot pay + UI split (7.5s) ───────────────────────────────────
add_cam(T1_CANNOTPAY_S, T1_CANNOTPAY_E + 0.3, {
    'scene':'03-cannotpay', 'type':'cam-ui',
    'caption':'But it cannot place an order. It cannot pay, in stablecoins or in fiat.',
})

# ── SCENE 04: Beat "It stops where the action begins" (4s overlay) ───────────
add_overlay(4.0, {
    'scene':'04-beat', 'type':'beat',
    'beatText':'It stops where\nthe action begins.',
    'beatSub':'',
})

# ── SCENE 05: Infrastructure problem statement (5.5s) ────────────────────────
add_cam(T1_INFRA_S, T1_INFRA_E + 0.5, {
    'scene':'05-infra', 'type':'cam-stmt',
    'stmtTitle':'Not a model\nproblem.',
    'stmtSub':'An infrastructure problem.',
    'caption':'And that is not a model problem. It\'s an infrastructure problem.',
})

# ── SCENE 06: Agents cannot transact (8s) ────────────────────────────────────
add_cam(T1_RAILS_S, T1_RAILS_E + 0.5, {
    'scene':'06-rails', 'type':'cam-stmt',
    'stmtTitle':'Agents can reason.\nThey cannot transact.',
    'stmtSub':'Nobody built the rails.',
    'caption':'Agents can reason, but they cannot transact. Because nobody built the rails for them to transact on.',
})

# ── SCENE 07: Abstraxn intro + name card (7.5s) ──────────────────────────────
add_cam(T1_ABSTRAXN_S, T1_ABSTRAXN_E + 0.5, {
    'scene':'07-abstraxn-name', 'type':'cam-name',
    'caption':'So that\'s what we\'ve been building with Abstraxn. Abstraxn gives agents 5 things.',
})

# ── SCENE 08: Card 01 Wallet (4s) ────────────────────────────────────────────
add_cam(T1_CARD1_S, T1_CARD1_E + 0.3, {
    'scene':'08-card01', 'type':'cam-protocol',
    'cardNum':'01', 'cardTitle':'WALLET',
    'cardSub':'Holds and moves agent funds',
    'caption':'One: a wallet where they can hold and move funds.',
})

# ── SCENE 09: Card 02 Identity (6.5s) ────────────────────────────────────────
add_cam(T1_CARD2_S, T1_CARD2_E + 0.3, {
    'scene':'09-card02', 'type':'cam-protocol',
    'cardNum':'02', 'cardTitle':'IDENTITY',
    'cardSub':'ERC-8004, verified before spend',
    'caption':'An identity in the form of ERC-8004 so they can be verified before they spend.',
})

# ── SCENE 10: Card 03 Discovery (4.5s) ───────────────────────────────────────
add_cam(T1_CARD3_S, T1_CARD3_E + 0.3, {
    'scene':'10-card03', 'type':'cam-protocol',
    'cardNum':'03', 'cardTitle':'DISCOVERY',
    'cardSub':'MCP, finds services and tools',
    'caption':'A discovery to find services and tools over MCP.',
})

# ── SCENE 11: Card 04 Payment (6.5s) ─────────────────────────────────────────
add_cam(T1_CARD4_S, T1_CARD4_E + 0.3, {
    'scene':'11-card04', 'type':'cam-protocol',
    'cardNum':'04', 'cardTitle':'PAYMENT',
    'cardSub':'X402 and MPP, protocol-agnostic',
    'caption':'A payment from which it can pay using X402 or MPP.',
})

# ── SCENE 12: Card 05 Settlement (5.5s) ──────────────────────────────────────
add_cam(T1_CARD5_S, T1_CARD5_E + 0.3, {
    'scene':'12-card05', 'type':'cam-protocol',
    'cardNum':'05', 'cardTitle':'SETTLEMENT\nLAYER',
    'cardSub':'Base, Solana, Polygon, Abstraxn web3 stack',
    'caption':'And a settlement layer that can power those transactions via Abstraxn web3 stack.',
})

# ── SCENE 13: Beat "This is not a roadmap" (4s overlay) ──────────────────────
add_overlay(4.0, {
    'scene':'13-beat', 'type':'beat',
    'beatText':'This is not\na roadmap.',
    'beatSub':'',
})

# ── SCENE 14: 200M proof camera (Take 2, 13s) ────────────────────────────────
add_cam(T2_ROADMAP_S, T2_ROADMAP_E + 0.3, {
    'scene':'14-200m-proof', 'type':'cam',
    'caption':'Abstraxn is already powering microtransactions through stablecoins. Microtransactions are the shape of agentic commerce.',
})

# ── SCENE 15: 200M stat card (8s overlay) ────────────────────────────────────
add_overlay(8.0, {
    'scene':'15-200m-stat', 'type':'stat',
    'statNum':'200M+',
    'statSub':'transactions via X402\nBase  ·  Solana  ·  Polygon',
})

# ── SCENE 16: B-roll Gemini 3D card cage (10s) ───────────────────────────────
add_broll(BROLL_F, 0.0, 10.0, {
    'scene':'16-broll-card', 'type':'broll',
    'caption':'Card rails are not ready to process transactions worth cents.',
})

# ── SCENE 17: Juniper $1.5T split stat camera (Take 2, 11s) ─────────────────
add_cam(T2_JUNIPER_S, T2_JUNIPER_E + 0.5, {
    'scene':'17-juniper', 'type':'stat-split',
    'statNum':'$1.5T',
    'statSub':'Agentic Commerce\nglobally by 2030',
    'statSource':'Juniper Research',
    'caption':'Juniper Research expects agentic commerce to reach $1.5 trillion globally by 2030.',
})

# ── SCENE 18: ACP/UCP roadmap (Take 2, 14s) ──────────────────────────────────
add_cam(T2_ACP_S, T2_ACP_E + 0.3, {
    'scene':'18-roadmap', 'type':'cam-roadmap',
    'caption':'We are adding support for ACP and UCP next. And UAP, once NPCI launches it.',
})

# ── SCENE 19: Beat "One SDK. One integration." (8s overlay) ──────────────────
add_overlay(8.0, {
    'scene':'19-beat-sdk', 'type':'beat',
    'beatText':'One SDK.\nOne integration.',
    'beatSub':'Agents integrate once. We handle the rest.',
})

# ── SCENE 20: End card (9s overlay) ──────────────────────────────────────────
add_overlay(9.0, {
    'scene':'20-end', 'type':'end',
})

# ── write outputs ─────────────────────────────────────────────────────────────
total = round(out_t, 3)
print(f"\nTotal output duration: {total:.1f}s ({int(total//60)}:{int(total%60):02d})")
print(f"EDL segments: {len(edl)}")
print(f"Timeline entries: {len(tl)}")

# Annotate EDL with total
edl_out = {'total_duration': total, 'src_video': str(SRC_VIDEO),
           'broll_video': str(BROLL_F), 'segments': edl}
EDL_F.parent.mkdir(parents=True, exist_ok=True)
EDL_F.write_text(json.dumps(edl_out, indent=2))
print(f"Saved → {EDL_F}")

TL_F.parent.mkdir(parents=True, exist_ok=True)
TL_F.write_text(json.dumps(tl, indent=2))
print(f"Saved → {TL_F}")

# Quick timeline summary
print("\nOutput timeline:")
for s in edl:
    print(f"  {s['out_start']:7.2f}–{s['out_end']:7.2f}s  {s['type']:8s}  {s['scene']}")
