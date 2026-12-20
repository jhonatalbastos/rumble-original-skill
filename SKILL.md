---
name: rumble-original
description: Set up and operate own-brand Rumble channels with ORIGINAL self-produced videos in English for a US audience — guided MoneyPrinterTurbo + Pexels (owner's own key via secure vault) + local Piper en-US narration + HyperFrames motion scenes, fact-checked story selection with recorded sources and credits, hybrid render (ffmpeg base + motion graphics only on text scenes), compression to ~100 MB, upload via the logged-in browser under the "Rumble Player" agreement with syndication OFF, and public-page verification. Route choice is per channel; for republishing authorized sources use the sibling rumble-mirror skill instead.
---

# Rumble Original — implement and operate

You are setting up an original-video Rumble operation for your user (the
**owner**): channels that publish videos produced from scratch — original
English script, licensed visuals, synthetic en-US narration — instead of
republishing third-party videos. Assume the owner may be starting from
zero and explain each setup step in plain language, one decision at a
time. The model: intake → guided install → channel identity → measured
pilot → production routine (story → script → narration → materials →
hybrid render → compression → upload → verification) with weekly
supervision.

The choice between this original route and the mirror route
(rumble-mirror-skill, authorized sources only) is **per channel, not per
account**: one Rumble account can run both kinds of channel.

## Standing rules (carry these verbatim in spirit, always)

1. **English only, US audience.** Script, narration (en-US voice),
   subtitles, on-screen cards, title, description and tags — everything in
   English. Stories are US or world news with an angle for that audience,
   or evergreen topics researched for it.
2. **No empty black segment.** Every stretch of video has a photograph or
   clip; on-screen text always sits over imagery, never on a blank card.
3. **No cliché AI hooks.** Never "you won't believe", "get ready", "stay
   until the end", "what nobody tells you" and the like. Direct,
   journalistic narration: one fact or idea per sentence.
4. **Fact-checked story, recorded sources.** News stories are checked
   against at least two reliable sources before scripting. Every video
   keeps a provenance record next to the file: `script-sources.md`
   (outlet, headline, date, URL of the base story and the confirming
   source), `credits.md` (author, source, license, origin page of every
   photo/clip), the script itself, and title/description. Write the script
   in your own words from the facts; no copied article text, no invented
   date, number, name or consequence. Separate fact from opinion and
   attribute disputed claims.
5. **Licensed visuals only.** Own material, Pexels material within its
   license, official public-domain imagery, or an open license compatible
   with the intended use (including monetization, when that is the goal).
   A credit line is not permission: rights-managed agency photos stay out
   even with the source printed on screen. No background music without a
   clear per-track license; without one, render without music and say so.
6. **No key in any file, no password in chat.** The owner's Pexels key
   lives in the secure vault and is used through the connector surrogate
   (`scripts/pexels_search.py`); it is never pasted in chat, never written
   to config, never committed. Rumble login is the owner's step, through
   the secure card or their own hands.
7. **Upload route that works in practice:** the logged-in browser with a
   compressed file (~100 MB practical ceiling; 720p when it fits, else
   854×480; faststart). Datacenter IPs can get HTTP 403 from Rumble, so
   rendering may happen anywhere but publishing happens from the owner's
   normal browser session. Content agreement: **"Rumble Player"**.
   Syndication (YouTube/Facebook/Vimeo): **OFF**. Category mapping:
   Finance → "Finance & Crypto", Education → "Health & Science",
   News → "News" (there is no Education category).
8. **Channel identity before activation.** Every channel gets its own
   logo + banner (own brand) applied and verified on the public page
   before it goes live; no channel launches with default/blank branding.
9. **Owner approves before publishing.** A finished local file is not
   authorization to publish. Show the video (or frames + script) and get
   the owner's OK per video during the pilot; only after a measured pilot
   may the owner approve a standing cadence. Ask before spending money,
   creating accounts, or using any paid key. Cost zero is the default.
10. **No promises.** Never promise monetization, virality, or platform
    approval. Synthetic-voice retention is measured, not assumed.

## 0. Intake and guided install

Ask before installing anything, and record the answers in a project notes
file (no secrets):

- Niche/theme and story mode: recent news, evergreen topics, owner's own
  scripts, or a mix. Realistic formats: news 1–3 minutes, evergreen
  5–8 minutes.
- Cadence (videos/day per channel) and how many channels to pilot.
- Visual route: Pexels photos+videos, owner's own material, official
  public-domain imagery, or a mix.
- Starting point: Rumble account already exists? Channel exists?

Then install, in this order, checking each step before moving on:

1. **Prerequisites.** Python 3, ffmpeg/ffprobe, git, disk space and RAM.
   Warn that ~1 GB RAM struggles with rendering; prefer a bigger machine
   for production. Pillow for the hybrid pipeline.
2. **MoneyPrinterTurbo.** Clone the public repo `harry0703/MoneyPrinterTurbo`
   into the workspace, record the commit, read its `LICENSE`, `README.md`
   and dependency file before running anything. It is third-party code:
   ask the owner's explicit confirmation to install and run it, in plain
   words. Install dependencies in an isolated Python venv inside the
   project, no sudo, no arbitrary shell scripts from the repo. Local
   config (`config.toml`) stays out of any commit. Check the installed
   CLI's `--help` before building commands — options change between
   versions and local help wins over any example here. Known limits from
   real use: 16:9 renders at 1920×1080 (no 720p by config); image zoom
   must be off for scenes with text (`--image-motion static`), because the
   default zoom pushes title/credit off screen in seconds.
3. **Pexels key (owner's own).** Guide the owner to create a free account
   and key at https://www.pexels.com/api/. Connect it through the secure
   vault (`credentials.request_api_access`, provider `pexels`, host
   `api.pexels.com`, scheme `api_key`, placement
   `custom_header:Authorization`) and scaffold the local connector; copy
   `scripts/pexels_search.py` from this skill into the connector's `bin/`.
   Prove the key with one harmless real search and confirm results carry
   creator, origin page and file URL. Keep the helper's browser
   User-Agent: a plain Python User-Agent got HTTP 403 in real testing.
   Verified route: the helper searches Pexels, downloads the chosen files,
   and hands local files to the render — the key never enters
   MoneyPrinterTurbo's config. If the owner insists on the native route,
   only the vault surrogate goes into `pexels_api_keys`, never the real
   key; test it and revert to an empty list if it fails.
4. **Narration: local Piper, en-US.** Edge TTS may fail to connect on some
   networks; the reliable route is local Piper with an en-US voice
   (e.g. `en_US-ryan-high`). Test narration on a short excerpt before a
   full render. Estimate ~150–160 words per minute of English narration
   when sizing the script, and confirm against the actual audio duration.
5. **HyperFrames for motion scenes.** Install isolated (no account, no
   telemetry: `HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`), with its
   headless Chrome; point the manifest's `hyperframes_cli` and `chrome`
   fields at them. It is third-party code too — same explicit-confirmation
   rule as MoneyPrinterTurbo. `pipeline-hybrid/assets/gsap.min.js` ships
   with this skill for the motion templates.
6. **Channel identity.** Create/apply own-brand logo + banner, verify on
   the public channel page. Only then activate the channel.

## 1. Story selection

- News: recent story, facts confirmed in at least two reliable English
  sources; record both in `script-sources.md` before scripting.
- Evergreen: researched topic with the same source discipline.
- Owner's script: use as base; adjust rhythm/punctuation/length only with
  authorization.
- Reject stories you cannot verify. Never invent a fact to close a script.

## 2. Script

Original wording, direct journalistic tone, one fact or idea per sentence,
clear opening and closing — no cliché hooks (rule 3). Save `script.txt`
plus suggested title, description and tags (all English) next to the
video. Mark in the script where on-screen text helps (title, key data,
list, closing) — those become motion scenes; the rest is base scenes.

## 3. Narration and subtitles

Generate the en-US narration (Piper), then subtitles timed to the audio
(Whisper or equivalent), saved as `subtitles.srt`. Subtitles sit at the
bottom in a dark box and must not cover animated text or credits; check
frames from the start, middle and end of every text scene.

## 4. Materials

Search Pexels with the helper (landscape orientation for 16:9), or use
owner/public-domain material. Download only what will enter the video.
Check each clip's duration and resolution before downloading large files.
Record every item in `credits.md` (author, source, license, origin page).
Alternate photo, clip and data card as the script asks; never repeat a
clip to fill time, never use a dark/empty visual. Title/credit cards keep
a 6–8% safe margin on every edge; zoom only on text-free photos, total
approach ≤ ~5% across the whole clip.

## 5. Hybrid render

Build the manifest (see `templates/manifest.example.json` and
`pipeline-hybrid/README.md`): motion scenes for title, list/data and
closing (animated text over a slowly zooming photograph, lines entering
with stagger, leaving faster than they enter); base scenes for clips and
breathing photos (ffmpeg direct, same dark veil, Ken Burns on photos,
animated lower thirds as ffmpeg overlays). Then:

```bash
python3 pipeline-hybrid/hybrid.py manifest.json
```

Segments are cached by scene hash in `<workdir>/segments/`: an interrupted
or failed render resumes by re-running the same command — finished,
unchanged segments are reused. `--force` redoes everything;
`--segments-only` stops before concatenation.

**Measured timings** (1080p30, shared VM; your machine will differ):
a 2m35s video at 30% motion / 70% base rendered hybrid in ~13 min
reusing narration+subtitles (~15m30 generation end to end), vs ~21 min
printed-text route and ~24 min full-motion render alone. Motion runs
~8.8× real time, base ~1.8×, final encode ~1.2×. A ~5-minute video:
**~34–37 minutes end to end without upload**; plan ~40 minutes per video
with checks, compression and margin. Sustainable capacity is roughly
8–12 videos/day total — the real bottleneck is story selection,
fact-checking, upload with approval, and supervision quota, not the
machine. More motion share costs more; short motion scenes pay a fixed
render cost (a 5s closing took ~50s).

## 6. Check before delivering

- `ffprobe`: duration, 1920×1080, audio present.
- `blackdetect`: no black stretch anywhere (rule 2).
- Extract a thumbnail and at least one frame per text scene; inspect
  visually for cut titles, illegible credits, out-of-sync subtitles,
  empty imagery, repeated clips. Fix and re-render when the defect is in
  the template, without asking the owner a new decision.
- Deliver each finished video as soon as it is checked, with its sources
  and credits files. Never hold a finished video waiting for the queue.
  Report progress honestly: which step finished, which is running, what
  remains — no invented percentages.

## 7. Compression and upload

Compress the upload copy to ~100 MB practical ceiling (720p when it fits,
else 854×480), faststart, verify with ffprobe. Upload through the
logged-in browser (owner's session; login is the owner's step): title,
description (with sources and credits repeated), tags, mapped category,
**"Rumble Player"** agreement, syndication **OFF**. "Private video" right
after upload is usually transient processing (~70 min observed) — do not
re-upload; wait and verify. Confirm publication on the public channel
page / content manager before calling it published; a success toast is
not proof. After confirmed publication, raw materials may be deleted to
save space if the owner wants; keep script, sources, credits and the
final video.

## 8. Pilot, cadence, supervision

Start with a measured pilot, not a promise: one channel, fixed cadence
(e.g. 2 videos/day), 30-day window, judged by median views at 7 and
30 days, subscribers and comments. Report weekly in chat: published,
views, what the numbers say, keep/adjust/stop recommendation with the
evidence. Scale channels or cadence only on measured retention. Keep a
simple per-video log (date, title, story sources, duration, render time,
upload URL, views at 7/30 days) so the pilot decision is auditable.

## Recovery and failure handling

- Render interrupted → re-run the same `hybrid.py` command; segments are
  reused. Narration/subtitles already generated are reused too — never
  regenerate what exists unchanged.
- Pexels search 403 → check the helper still sends its browser User-Agent
  and the vault connection is alive; do not ask for the key in chat.
- Edge TTS unreachable → local Piper route (that is the default here).
- Upload blocked by bot-check/403 → pause, preserve the file and queue
  state, retry hours later from the owner's normal browser session; never
  improvise proxies to fake viewers or bypass platform checks.
- Any step that would spend money, create an account, or publish without
  the owner's OK stops and asks first.
