# Per-video provenance templates

Copy these three files into each video's folder before rendering. Together
they are the provenance record of the video: what the story is, where the
facts came from, and what every visual is licensed under.

## script.txt

```
TITLE: <English title for a US audience>
DESCRIPTION: <2-4 sentences, English, with sources and credits repeated>
TAGS: <comma-separated English tags>

[SCENE: motion — title]
<Narration text, one fact or idea per sentence. No cliché AI hooks.>

[SCENE: base — clip]
<Narration text.>

[SCENE: motion — list]
<Narration text matching the on-screen items, in order.>

[SCENE: motion — closing]
<What happens next, only confirmed steps.>
```

## script-sources.md

```markdown
# Sources — <video title>

Story mode: news | evergreen | owner script
Checked on: <date>

## Base story
- Outlet:
- Headline:
- Date:
- URL:

## Confirming source (independent)
- Outlet:
- Headline:
- Date:
- URL:

## Facts used, and where each was confirmed
- <fact> — base story / confirming source / both

## Disputed or unconfirmed points (attributed, or left out)
- <claim> — attributed to <who> / left out because unconfirmed
```

## credits.md

```markdown
# Credits — <video title>

| File | Author/creator | Source | License | Origin page |
|---|---|---|---|---|
| materials/title-photo.jpg | | Pexels | Pexels License | |
| materials/01-clip.mp4 | | Pexels | Pexels License | |
| materials/02-photo.jpg | | own material / public domain | | |

Music: none (no clear per-track license) — or: <track, author, license, URL>
Narration: local Piper, en-US voice <voice name>
```
