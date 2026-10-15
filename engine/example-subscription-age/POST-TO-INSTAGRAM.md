# Reel: "Why everything is becoming a subscription"

**Status: NOT APPROVED. Do not post.** Rohit has not approved the video or the caption. Post only after an explicit "yes" on both.

## What it is

| Item | Value |
|---|---|
| Video | `reels/subscription-age/subscription-age-reel.mp4` (2:05, 1080x1920, 30 fps, H.264 + AAC, loudness -14 LUFS, 98 MB). Not committed: too big for GitHub. Rebuild with the steps below |
| Script | Rohit's 8-scene Hinglish script, word for word (`lines.json`). Scene 8 is spoken in English, as written |
| Style | Cinematic motion graphics with cartoon Roheit as the lower-third guide. No Antier branding; only the `@roheit.ai` end tag |
| Voice | Roheit Voice (Rohit's clone, `reels/voice/roheit_voice.py --pauses`), so the script's PAUSE beats are kept |
| Music and sound | Original, synthesised in `audio.py`. No licensed audio |
| Account | Instagram @roheit.ai, Publora platformId `instagram-17841462894075118` |

## Scenes

| # | Shows |
|---|---|
| 1 | Sepia film leader, then old polaroids drop in: a family with a TV, a car, a CD, a computer. Film burn, cut to black. FROM OWNERSHIP / TO ACCESS |
| 2 | A phone fills with subscription tiles (music, movies, software, cloud, fitness, food, then a burst). One coin falls and fades; every tile gets a renew badge |
| 3 | Cash register: BUY → PAYMENT → END. It turns into a loop: SUBSCRIBE → MONTHLY PAYMENT → CONTINUE → RENEW, with a customer orbiting. ONE CUSTOMER ↓ RECURRING REVENUE, then customers, revenue bars and dashed future months |
| 4 | A person from behind facing ₹12,000 ONE-TIME (sinks, turns red) and ₹999 / MONTH (lifts, turns green). OWNERSHIP struck through, CONVENIENCE. |
| 5 | Red glitch. One ₹199 tile becomes 5, 10, 20 (₹199 / ₹499 / ₹999), they stack into one tall total, then shatter into small pieces; a dashed outline of the total stays. SMALL PAYMENTS. BIG TOTAL. |
| 6 | DVD, song file and software CD box dissolve into particles that become LOGIN, ACCOUNT, ACTIVE PLAN. A movie you access (disc struck out), software you get a key to |
| 7 | Camera flies through a neon city. Car, home, workspace, healthcare, education each show SUBSCRIBE; on "Everything monthly" every building says SUBSCRIBE. ‘WHAT DO YOU OWN?’ |
| 8 | One person sitting alone in front of a screen that types WHAT DO YOU ACTUALLY OWN?, in silence. THE AGE OF OWNERSHIP / IS BECOMING / THE AGE OF ACCESS. BUY LESS. ACCESS MORE. Fade, @roheit.ai |

## Things added for the visuals (check these)

- Icons only for the subscription categories (no app names or logos).
- Scene 3 chart has no numbers: 8 solid bars (past months), 4 dashed (future months), 8 customer icons.
- Scene 5 tiles show only the script's three prices (₹199, ₹499, ₹999), repeated. No total figure is shown.
- The script's spoken outro is not included (no "Follow for more videos like this!"), so nothing is added to the script. The `@roheit.ai` end tag is kept.

## Caption (draft, awaiting approval)

```
Ek time tha, jab hum cheezein buy karte the.

Aaj hum cheezein own kam, subscribe zyada kar rahe hain.

Music, movies, software, cloud storage, fitness, food. Har subscription individually chhota lagta hai. Lekin cost disappear nahi hoti. Bas chhote pieces mein hide ho jaati hai.

How much of your life do you actually own?

#SubscriptionEconomy #Business #Ownership #Hinglish
```

## Rebuild

```
python ../voice/roheit_voice.py --pauses --vmax 0   # voice.mp3 + words.json from lines.json
python build_html.py                               # reel.html from base.js + scenes.js + roheit.js
python fake_words.py                               # optional: placeholder timings to check layout before the voice exists
python render.py stills 5 40 80 120                 # review/still_*.jpg
python render.py                                   # video.mp4, 10 parallel workers
python audio.py                                    # mix.wav + subscription-age-reel.mp4
```
