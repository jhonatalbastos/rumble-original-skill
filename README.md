# Rumble Original — a Muse skill

A reusable method for running **own-brand Rumble channels with original,
self-produced videos**, operated end to end by your Muse. Instead of
republishing someone else's videos, each video is produced from scratch:
a fact-checked story or evergreen topic → an original English script with
recorded sources → licensed visuals (Pexels with your own key, your own
material, or official public-domain imagery) with archived credits →
en-US narration and burned-in subtitles → a hybrid render (ffmpeg base +
motion graphics only where text appears) → upload to Rumble through the
logged-in browser → verification on the public page.

Content is **English only, made for a US audience**: script, narration
(en-US voice), subtitles, on-screen cards, title, description and tags.

## Two routes, chosen per channel

This repo is the **original route**. Its sibling,
[rumble-mirror-skill](https://github.com/jhonatalbastos/rumble-mirror-skill),
is the **mirror route** for republishing *authorized* sources. The choice
is **per channel, not per account**: the same Rumble account can run mirror
channels and original channels side by side. If you want to republish a
source you have documented authorization for, use the mirror skill; if you
want videos you produce yourself, use this one.

## How to use it in another Muse account

1. Point your Muse at this repository and ask it to install the skill:
   it reads `SKILL.md`, copies this folder into its custom skills, and
   walks you through setup one decision at a time.
2. Setup covers: intake questions (niche, cadence, video length), guided
   installation of MoneyPrinterTurbo (third-party code — your Muse asks
   for your explicit confirmation before running it), your own free Pexels
   API key connected through the secure vault (never pasted in chat),
   local Piper en-US narration, HyperFrames for the motion scenes, and
   channel identity (logo + banner) before activation.
3. Production runs on your Muse computer. A ~5-minute video takes roughly
   **34–37 minutes end to end without upload** (measured); plan ~40 minutes
   per video including checks and compression. The real bottleneck is
   story selection and fact-checking, not the machine.

## What's inside

- `SKILL.md` — the executable skill: prerequisites, guided install, the
  full story→script→narration→materials→hybrid render→compression→upload→
  verification flow, standing rules, measured timings, interruption
  recovery.
- `pipeline-hybrid/` — the hybrid renderer (`hybrid.py`): ffmpeg encodes
  base scenes directly; HyperFrames renders only the text scenes (title,
  list/data, closing) with animated text over a slowly zooming photograph.
  Finished segments are reused on re-runs, so an interrupted render resumes
  instead of restarting.
- `scripts/pexels_search.py` — Pexels search helper that uses the key from
  the secure vault; the key never appears in code or config files.
- `templates/` — manifest, script, sources and credits templates. Every
  video keeps its provenance record: story, sources, credits, script.

## Standing rules baked into the skill

- English only, for a US audience — everything, including metadata.
- No static black-background segment without imagery; on-screen text
  always sits over a photograph or clip.
- No cliché AI hooks ("you won't believe", "stay until the end", "what
  nobody tells you"): direct, journalistic narration.
- Every story fact-checked against at least two reliable sources, recorded
  in `script-sources.md`; every visual credited in `credits.md`. A credit
  line is not a license — only own material, Pexels material within its
  license, official public-domain imagery, or a compatible open license.
- Upload through the logged-in browser with a compressed file
  (~100 MB practical ceiling, 720p when it fits, faststart), the
  "Rumble Player" content agreement, syndication OFF, mapped category,
  and the channel's own visual identity applied before activation.
- Nothing is published without the owner's approval of the finished video;
  no spending; no key in any file.

## Honest limits

- Synthetic voice + stock imagery retention is the unknown to measure on a
  test channel before scaling; the skill includes a measured pilot
  (median views at 7/30 days, subscribers, comments) instead of promises.
- Nobody can promise monetization, virality, or platform approval.
- Some steps are documented procedure rather than scripted automation
  (story research, script writing, upload clicks, verification); the
  render pipeline and the Pexels helper are code.
