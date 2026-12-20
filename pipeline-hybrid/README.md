# Hybrid video production pipeline

The standard render route of this skill, chosen after comparing, on the
same script, a printed-text version (MoneyPrinterTurbo) against a
full-motion version (HyperFrames). The visual gain of motion lives where
text appears — title, list/data, closing — so only those scenes pay the
frame-by-frame Chromium capture cost; the rest of the video is encoded
directly with ffmpeg.

## How it works

1. **Motion scenes** (title, list/data, closing): rendered by HyperFrames.
   Photographic background with slow zoom (Ken Burns) or a clip, dark veil,
   animated text in front entering line by line with stagger and a smooth
   curve, leaving faster than it enters. No subtitles, no audio at this
   stage.
2. **Base scenes** (clips and breathing photos): encoded directly with
   ffmpeg at 1920×1080, 30 fps, with the same dark veil as the motion
   scenes so transitions don't jump in color. Photos get Ken Burns via
   `zoompan`. Lower thirds on base scenes are animated ffmpeg overlays —
   same look, same rising entrance — because rendering the whole scene in
   HyperFrames just for the lower third would cancel the saving.
3. **Concatenation by copy** of the segments (all in the same format:
   H.264 CRF 18, yuv420p, 30 fps, fixed timescale, no audio).
4. **Single final encode**: subtitles burned at the bottom (dark box, not
   covering animated text) + narration in AAC, CRF 20, faststart.

## Recovery

Segments live in `<workdir>/segments/`, each with a hash marker of its
scene manifest. If a step fails or the process is interrupted, run the
same command again: finished, unchanged segments are reused and only what
is missing is redone. `--force` redoes everything; `--segments-only` stops
before concatenation.

## Input: the manifest

One JSON per video. Relative paths resolve from the manifest's folder.

```json
{
  "title": "Video title",
  "total_duration": 155.09,
  "audio": "narration.wav",
  "subtitles": "subtitles.srt",
  "output": "video-final.mp4",
  "workdir": "hybrid-work",
  "hyperframes_cli": "path/to/hyperframes",
  "chrome": "path/to/chrome-headless-shell",
  "scenes": [
    {"type": "motion", "start": 0.0, "duration": 17.9,
     "background": {"type": "photo", "file": "materials/title-photo.jpg"},
     "texts": [
       {"style": "kicker", "text": "TECHNOLOGY · UNITED STATES", "at": 0.4},
       {"style": "title", "text": "Headline line one", "at": 1.1},
       {"style": "footer", "text": "Source: Outlet Name", "at": 2.8}],
     "text_out_at": 5.2,
     "lower_thirds": [
       {"title": "Agency Name", "subtitle": "What it is",
        "at": 6.0, "duration": 10.5}]},
    {"type": "base", "start": 17.9, "duration": 10.4,
     "material": "materials/01-clip.mp4",
     "lower_thirds": [
       {"title": "Key term", "subtitle": "short explanation",
        "at": 1.6, "duration": 8.0}]},
    {"type": "motion", "start": 90.0, "duration": 24.1,
     "background": {"type": "photo", "file": "materials/list-photo.jpg"},
     "texts": [
       {"style": "kicker", "text": "WHAT IS BEING ASKED", "at": 0.4},
       {"style": "item", "number": 1, "text": "First item", "at": 0.9}],
     "text_out_at": 23.0}
  ]
}
```

- `start` is informational (timeline position); scene order is array order
  and durations must add up to `total_duration`.
- Times inside a scene (`at`, `text_out_at`, lower thirds) are relative to
  the scene start.
- Motion text styles: `kicker`, `title`, `footer`, `item` (with `number`,
  for lists appearing item by item in narration rhythm).
- Motion background can be `photo` (zooming) or `clip`.
- A lower third cannot cross the scene boundary: fit `at`/`duration`
  inside the scene.

A complete fictional example: `../templates/manifest.example.json`.

## Running

```bash
python3 hybrid.py manifest.json
```

Prerequisites: ffmpeg/ffprobe, Python 3 with Pillow, HyperFrames installed
isolated (CLI named in the manifest) and the `chrome-headless-shell` named
in `chrome`. Motion rendering runs with no account and no telemetry
(`HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`) and with `TMPDIR` inside
the workdir, since small `/tmp` partitions break Chromium capture.

## Permanent production rules

- No empty black stretch: every stretch has imagery, and on-screen text
  always sits over a photograph.
- No cliché AI hooks; direct narration.
- Subtitles at the bottom, never covering animated text.
- No music without a clear license; nothing published without approval;
  no spending; no key in any file.
- Check before delivering: ffprobe, blackdetect with no black stretch,
  visual inspection of frames across the whole video.

## Measured timings and capacity

Measured on a shared VM at 1080p30 (your machine will differ), same
2m35s video at 30% motion / 70% base:

- Hybrid generation: **~13 min** reusing narration and subtitles (motion
  ~7 min, base ~3 min, concat ~1 s, final encode ~3 min); ~15m30
  generation end to end including narration and subtitle timing.
- Same video, other routes: printed text ~21 min total generation;
  full motion ~24 min of rendering alone.
- Measured rates: motion ~8.8× real time, base ~1.8×, final encode ~1.2×.
- Extrapolated 5-minute video at the same ratio: ~25–26 min generation,
  ~31–33 min end to end without upload; with story work, checks and
  compression, plan **~40 min per video** and **8–12 videos/day total**
  as a sustainable ceiling. The real limit is story selection,
  fact-checking, upload with approval and supervision — not the machine.
- Caveats: higher motion share costs more; short motion scenes pay a
  fixed render cost (a 5s closing took ~50s); base rate varies with clip
  complexity.
