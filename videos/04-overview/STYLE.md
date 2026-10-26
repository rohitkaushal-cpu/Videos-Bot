# Film 04: style spec (Joule Work grammar, Abstraxn brand)

Reference: ref04, Joule Work overview (1:33, 25 fps, -14.3 LUFS, about 27 cuts, music only). Rohit's rulings, 2026-10-26: copy Joule's sound, animation, style and UI treatment; use the Abstraxn brand (green, black, Figtree, the Abstraxn mark); **Rohit supplies the script**.

## The Joule grammar, beat by beat (measured)
| Time | Beat | Technique |
|---|---|---|
| 0:00-1.5 | Dark indigo; a point of light grows into the mark and blooms with light rays | Logo reveal, light burst |
| 1.5-3 | White field with a soft colour fog at the bottom; logo + product name; a thin loader line | Brand card |
| 3-6 | The app's sidebar icons drop in, then the whole app window settles in; the headline types itself word by word in the empty state ("The new UI for AI") | UI build-up |
| 6-8.5 | Camera pushes into the prompt box; text types with a caret; extreme close-up as the cursor clicks Send | Typed prompt + push-in |
| 8.5-11 | The sent message floats as a pill on the gradient; three typing dots; the result table slides up | Request → result |
| 11-13 | Window shifts right; a 3-line statement in big light type fills the left ("People express goals."), with the last word fading in colour | Value line beside UI |
| 13-15 | Second prompt typed ("Process the first one") | |
| 14-15.5 | Cut to dark: the brand shape as a huge soft, glowing 3D blob; one line, the last word ghosted then filled ("AI gets them done.") | Dark interstitial |
| 15.5-19.5 | White: the reply typed big ("Got you! I would suggest…"), then it shrinks into the chat; an action button fills on hover and is clicked | Reply + button |
| 19.5-21.5 | Dark: a row of glowing dots appears one by one, then a toast card ("New Space created", "View Space") | Process beat |
| 22-27 | Sidebar icon zoom; skeleton placeholders resolve into the real page (title, cards, photo) | Skeleton → content |
| 27.5-29 | Dark: "Insights and agents / reliably orchestrated…" (words light up one by one) | Dark interstitial |
| 29-36 | UI with value lines below or beside it: "across systems and domains." / "Unmatched business context." / "Built in." / "Secure and governed." | Value lines |
| 38-40 | Click Confirm → a success modal with a check icon ("Replacement confirmed") | Success moment |
| 40-42 | Dark: "Unlock autonomous workflows." | Interstitial |
| 42-50 | Phone mock "Even on the go."; voice mode with waveform pill; the quote types in ("Hey Joule, let's work on…") | Mobile + voice |
| 50-1:33 | Continues the same pattern (later beats in ref04/sheet): "Web · Mobile · Desktop", a task checklist 1/4 → 4/4, generated deck, "Done!" + file chip, a suggested next action, the logo end card, the master brand card | |

**Rhythm:** a new beat every 2-4 s. It alternates LIGHT (UI) and DARK (one line of type over the brand blob) about every 10-15 s. Nothing ever hard-cuts inside a UI scene: the camera glides (push-ins, slow drift, scale 1.0 → 1.08). Easing is a soft expo-out on every move.
**Type:** one humanist sans, light and regular weights only, sentence case, a full stop on every line. Value lines are 2-4 words. The last word of a line arrives a beat later, starting ghosted at about 30% and then filling.
**UI:** real product screens, simplified (skeleton bars stand in for the detail). White cards with 12-16 px radius and a hairline border, a soft coloured shadow and a gradient fog behind them. The cursor is large and visible. Typing goes character by character with a caret.
**Sound:** music only, no voice, no narration. An airy, pulsing electronic bed (about 100-110 BPM), light whooshes on the dark interstitials, a soft click on button presses. Loudness -14 LUFS.

## The Abstraxn mapping
| Joule | Abstraxn |
|---|---|
| Indigo/purple dark | #0A0A0A black with a #72E3AD green glow |
| White + lavender fog | White/off-white + soft mint fog (#72E3AD at low opacity) |
| Joule diamond / star blob | The Abstraxn mark (and a soft 3D blob drawn from it) |
| SAP 72 typeface | Figtree (UI and lines), JetBrains Mono for IDs and receipts |
| Joule chat UI | The Abstraxn dashboard / KYI flow: plain-English rule → read-back → Precept sealed → payment check (allow / deny / ask a human) → signed receipt |
| "Got you!" reply, success modal | KYI read-back, "Confirmed. Locked.", the signed-receipt modal |

Facts on screen come only from `data/` and Rohit's script; **(claim)** numbers need his OK. No em dashes on screen.
