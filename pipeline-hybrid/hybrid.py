#!/usr/bin/env python3
"""Hybrid video production pipeline (the standard route of this skill).

Base scenes (clip or photo with Ken Burns) are encoded directly with ffmpeg.
Motion scenes (title, list/data, closing) are rendered by HyperFrames, with a
slow-zoom photographic background and animated text in front. Lower thirds on
base scenes are animated ffmpeg overlays with the same look as the motion
scenes, without frame-by-frame capture cost.

Usage:  python3 hybrid.py manifest.json [--force] [--segments-only]

The manifest describes input, output and the scene list (see README.md in
this folder). Finished segments live in <workdir>/segments and are reused on
a re-run when the scene manifest is unchanged: if a step fails or is
interrupted, just run again and only what is missing is redone.
"""
import argparse, hashlib, html, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH, HEIGHT, FPS = 1920, 1080, 30
SEG_V = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "30000"]


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run(cmd, env=None, label=""):
    t0 = time.time()
    log(f"$ {' '.join(str(c) for c in cmd[:6])} ... {label}")
    r = subprocess.run(cmd, env=env, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True)
    dt = time.time() - t0
    if r.returncode != 0:
        print(r.stdout[-4000:])
        raise SystemExit(f"FAILED ({r.returncode}) in {dt:.1f}s: {label or cmd[0]}")
    return dt


def duration_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return -1.0


def hash_scene(scene):
    return hashlib.sha256(json.dumps(scene, sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- visuais
def make_veil(path):
    """Dark gradient from the left, same veil as the motion scenes CSS."""
    from PIL import Image
    img = Image.new("RGBA", (WIDTH, HEIGHT))
    px = img.load()
    stops = [(0.0, 0.72), (0.55, 0.45), (1.0, 0.18)]
    for x in range(WIDTH):
        f = x / (WIDTH - 1)
        for (x0, a0), (x1, a1) in zip(stops, stops[1:]):
            if x0 <= f <= x1:
                alpha = a0 + (a1 - a0) * (f - x0) / (x1 - x0)
                break
        color = (5, 10, 20, int(alpha * 255))
        for y in range(0, HEIGHT, 4):
            for yy in range(y, min(y + 4, HEIGHT)):
                px[x, yy] = color
    img.save(path)


def make_lower(path, title, subtitle):
    """Lower third as transparent PNG, same look as the motion CSS."""
    from PIL import Image, ImageDraw, ImageFont
    font_candidates = ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    font_path = next((f for f in font_candidates if os.path.exists(f)), None)
    big_font = ImageFont.truetype(font_path, 64)
    small_font = ImageFont.truetype(font_path.replace("-Bold", "-Regular")
                                 if font_path and os.path.exists(font_path.replace("-Bold", "-Regular"))
                                 else font_path, 38)
    measure = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = max(measure.textlength(title, font=big_font),
            measure.textlength(subtitle, font=small_font)) + 44 * 2 + 12
    w = min(int(w), 1180)
    h = 30 + 72 + 10 + 48 + 34
    img = Image.new("RGBA", (w, h), (6, 14, 26, 199))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 12, h], fill=(37, 211, 102, 255))
    d.text((56, 28), title, font=big_font, fill=(255, 255, 255, 255))
    d.text((56, 28 + 82), subtitle, font=small_font, fill=(207, 227, 214, 255))
    img.save(path)
    return w, h


# ---------------------------------------------------------------- scenes base
def scene_base(scene, seg, workdir, veil):
    dur = scene["duration"]
    material = scene["material"]
    is_photo = material.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    cmd = ["ffmpeg", "-y", "-v", "error"]
    if is_photo:
        cmd += ["-loop", "1", "-i", material]
        background = (f"[0:v]scale=2112:1188:force_original_aspect_ratio=increase,"
                 f"crop=2112:1188,zoompan=z='1+0.09*on/{int(dur*FPS)}':"
                 f"x='iw/2-(iw/zoom/2)-26*on/{int(dur*FPS)}':y='ih/2-(ih/zoom/2)':"
                 f"d={int(dur*FPS)}:s={WIDTH}x{HEIGHT}:fps={FPS}[bg]")
    else:
        cmd += ["-stream_loop", "-1", "-i", material]
        background = (f"[0:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
                 f"crop={WIDTH}:{HEIGHT},fps={FPS}[bg]")
    cmd += ["-i", veil]
    filters = [background, "[bg][1:v]overlay=0:0[v0]"]
    current, idx = "v0", 2
    for j, lt in enumerate(scene.get("lower_thirds", [])):
        png = os.path.join(workdir, f"lower-{os.path.basename(seg)}-{j}.png")
        make_lower(png, lt["title"], lt["subtitle"])
        cmd += ["-loop", "1", "-i", png]
        em, ldur = lt["at"], lt["duration"]
        # sobe 44px e ganha opacidade em 0,6s; sai em 0,45s (como no motion)
        filters.append(
            f"[{idx}:v]format=yuva420p,"
            f"fade=t=in:st={em}:d=0.6:alpha=1,"
            f"fade=t=out:st={em+ldur-0.45}:d=0.45:alpha=1[lt{j}]")
        filters.append(
            f"[{current}][lt{j}]overlay=x=134:"
            f"y='120+44*(1-min(max((t-{em})/0.6,0),1))'"
            f":enable='between(t,{em},{em+ldur})'[v{j+1}]")
        current, idx = f"v{j+1}", idx + 1
    cmd += ["-filter_complex", ";".join(filters), "-map", f"[{current}]",
            "-t", str(dur), "-an"] + SEG_V + [seg]
    return run(cmd, label=f"base {os.path.basename(seg)}")


# ---------------------------------------------------------------- scenes motion
CSS = """
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:1920px; height:1080px; overflow:hidden; background:#0b1220;
    font-family: Inter, Roboto, "Noto Sans", sans-serif; }
  #root { position:absolute; inset:0; }
  .bgwrap { position:absolute; inset:0; overflow:hidden; }
  .bgimg { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
  .bgvid { position:absolute; left:0; top:0; width:1920px; height:1080px; object-fit:cover; }
  .veil { position:absolute; inset:0; z-index:2;
    background:linear-gradient(90deg, rgba(5,10,20,.72) 0%, rgba(5,10,20,.45) 55%, rgba(5,10,20,.18) 100%); }
  .overlay { position:absolute; inset:0; pointer-events:none; }
  .panel { position:absolute; left:134px; top:150px; max-width:1250px; }
  .kicker { color:#8cf0b4; font-size:40px; font-weight:700; letter-spacing:3px; margin-bottom:34px;
    text-shadow:0 2px 14px rgba(0,0,0,.65); }
  .title { color:#fff; font-size:92px; font-weight:900; line-height:1.14;
    text-shadow:0 4px 26px rgba(0,0,0,.7); }
  .footer { color:#e1e6eb; font-size:36px; margin-top:44px; text-shadow:0 2px 12px rgba(0,0,0,.7); }
  .item { color:#fff; font-size:62px; font-weight:700; line-height:1.25; margin-top:36px;
    text-shadow:0 4px 22px rgba(0,0,0,.7); }
  .item .num { display:inline-block; width:72px; height:72px; line-height:72px; text-align:center;
    border-radius:50%; background:#25d366; color:#062b16; font-size:44px; margin-right:22px;
    vertical-align:middle; }
  .lower { position:absolute; left:134px; top:120px; background:rgba(6,14,26,.78);
    border-left:12px solid #25d366; border-radius:10px; padding:30px 44px 34px; max-width:1180px; }
  .lower-big { color:#fff; font-size:64px; font-weight:900; line-height:1.12; }
  .lower-small { color:#cfe3d6; font-size:38px; margin-top:10px; line-height:1.25; }
"""


def scene_motion(scene, seg, workdir, cfg):
    dur = scene["duration"]
    proj = os.path.join(workdir, os.path.basename(seg)[:-4] + "-project")
    assets = os.path.join(proj, "assets")
    os.makedirs(assets, exist_ok=True)
    background = scene["background"]
    nome_background = os.path.basename(background["file"])
    shutil.copy(background["file"], os.path.join(assets, nome_background))
    shutil.copy(os.path.join(HERE, "assets", "gsap.min.js"),
                os.path.join(assets, "gsap.min.js"))
    tweens = []
    if background["type"] == "photo":
        bg = (f'<div id="bg" class="clip bgwrap" data-start="0" data-duration="{dur}" '
              f'data-track-index="0" style="z-index:1">'
              f'<img class="bgimg" src="assets/{nome_background}" alt=""/></div>')
        tweens.append(f'tl.fromTo("#bg .bgimg", {{scale:1.0, x:0}}, '
                      f'{{scale:1.09, x:-26, duration:{dur}, ease:"sine.inOut"}}, 0);')
    else:
        bg = (f'<video id="bg" class="clip bgvid" data-start="0" data-duration="{dur}" '
              f'data-track-index="0" style="z-index:1" src="assets/{nome_background}" '
              f'muted playsinline></video>')
    lines = []
    for t in scene.get("texts", []):
        subtitle_style = t["style"]
        if subtitle_style == "item":
            lines.append(f'<div class="item anim"><span class="num">{t["number"]}</span>'
                          f'{html.escape(t["text"])}</div>')
        else:
            lines.append(f'<div class="{subtitle_style} anim">{html.escape(t["text"])}</div>')
    ovs = ""
    if lines:
        ovs += (f'<div id="ov" class="clip overlay" data-start="0" data-duration="{dur}" '
                f'data-track-index="1" style="z-index:5"><div class="panel">'
                + "".join(lines) + "</div></div>")
        for j, t in enumerate(scene["texts"]):
            tweens.append(f'tl.fromTo("#ov .anim:nth-child({j+1})", {{opacity:0, y:44}}, '
                          f'{{opacity:1, y:0, duration:0.7, ease:"power3.out"}}, {t["at"]});')
        if scene.get("text_out_at") is not None:
            tweens.append(f'tl.to("#ov .panel", {{opacity:0, y:-18, duration:0.35, '
                          f'ease:"power2.in"}}, {scene["text_out_at"]});')
    for j, lt in enumerate(scene.get("lower_thirds", [])):
        em, ldur = lt["at"], lt["duration"]
        ovs += (f'<div id="lt{j}" class="clip overlay" data-start="{em}" '
                f'data-duration="{ldur}" data-track-index="1" style="z-index:5">'
                f'<div class="lower"><div class="lower-big">{html.escape(lt["title"])}</div>'
                f'<div class="lower-small">{html.escape(lt["subtitle"])}</div></div></div>')
        tweens.append(f'tl.fromTo("#lt{j} .lower", {{opacity:0, y:44}}, '
                      f'{{opacity:1, y:0, duration:0.6, ease:"power3.out"}}, {em + 0.2});')
        tweens.append(f'tl.to("#lt{j} .lower", {{opacity:0, y:-18, duration:0.45, '
                      f'ease:"power2.in"}}, {em + ldur - 0.45});')
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1920, height=1080"/>
<script src="assets/gsap.min.js"></script><style>{CSS}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{dur}"
     data-width="1920" data-height="1080" data-fps="30">
  {bg}<div class="veil"></div>{ovs}
</div><script>
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join(tweens)}
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = tl;
</script></body></html>"""
    open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(doc)
    raw = seg + ".raw.mp4"
    tmp_dir = os.path.join(workdir, "tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    env = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1",
               TMPDIR=tmp_dir)
    if cfg.get("chrome"):
        env["HYPERFRAMES_BROWSER_PATH"] = cfg["chrome"]
    dt = run([cfg["hyperframes_cli"], "render", proj, "-o", raw,
                "-q", "looks", "--crf", "18", "--quiet"],
               env=env, label=f"motion {os.path.basename(seg)}")
    dt += run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-t", str(dur),
                 "-an"] + SEG_V + [seg], label="normalize motion")
    os.remove(raw)
    return dt


# ---------------------------------------------------------------- montagem
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--force", action="store_true", help="redo every segment")
    ap.add_argument("--segments-only", action="store_true")
    args = ap.parse_args()
    cfg = json.load(open(args.manifest, encoding="utf-8"))
    base_dir = os.path.dirname(os.path.abspath(args.manifest))

    def resolve(p):
        return p if os.path.isabs(p) else os.path.join(base_dir, p)

    for key in ("audio", "subtitles", "output", "hyperframes_cli", "chrome"):
        if cfg.get(key):
            cfg[key] = resolve(cfg[key])
    for scene in cfg["scenes"]:
        if scene.get("material"):
            scene["material"] = resolve(scene["material"])
        if scene.get("background"):
            scene["background"]["file"] = resolve(scene["background"]["file"])
    workdir = resolve(cfg.get("workdir", "hybrid-workdir"))
    seg_dir = os.path.join(workdir, "segments")
    os.makedirs(seg_dir, exist_ok=True)
    veil = os.path.join(workdir, "veil.png")
    if not os.path.exists(veil):
        make_veil(veil)

    timings, segments = {}, []
    t_total = time.time()
    for i, scene in enumerate(cfg["scenes"]):
        seg = os.path.join(seg_dir, f"seg{i:02d}-{scene['type']}.mp4")
        marker = seg + ".json"
        h = hash_scene(scene)
        ready = (not args.force and os.path.exists(seg) and os.path.exists(marker)
                  and json.load(open(marker)).get("hash") == h
                  and abs(duration_of(seg) - scene["duration"]) < 0.2)
        if ready:
            log(f"seg{i:02d} {scene['type']}: reused")
            timings[f"seg{i:02d}-{scene['type']}"] = 0.0
        else:
            if scene["type"] == "motion":
                dt = scene_motion(scene, seg, workdir, cfg)
            else:
                dt = scene_base(scene, seg, workdir, veil)
            json.dump({"hash": h}, open(marker, "w"))
            timings[f"seg{i:02d}-{scene['type']}"] = round(dt, 1)
            log(f"seg{i:02d} {scene['type']}: {dt:.1f}s")
        segments.append(seg)
    if args.segments_only:
        print(json.dumps(timings, indent=2)); return

    concat_list = os.path.join(workdir, "concat.txt")
    open(concat_list, "w").write("".join(f"file '{s}'\n" for s in segments))
    combined = os.path.join(workdir, "combined.mp4")
    timings["concat"] = round(run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", concat_list, "-c", "copy", combined], label="concat copy"), 1)

    subtitle_style = ("FontName=Noto Sans,FontSize=17,Bold=1,PrimaryColour=&HFFFFFF,"
              "BackColour=&H90000000,BorderStyle=3,Outline=1,Shadow=0,"
              "Alignment=2,MarginV=28")
    timings["final_encode"] = round(run(
        ["ffmpeg", "-y", "-v", "error", "-i", combined, "-i", cfg["audio"],
         "-vf", f"subtitles='{cfg["subtitles"]}':force_style='{subtitle_style}'",
         "-t", str(cfg["total_duration"]), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
         "-movflags", "+faststart", cfg["output"]], label="final encode"), 1)
    timings["total"] = round(time.time() - t_total, 1)
    json.dump(timings, open(os.path.join(workdir, "timings.json"), "w"), indent=2)
    log(f"ready: {cfg['output']} in {timings['total']}s")
    print(json.dumps(timings, indent=2))


if __name__ == "__main__":
    main()
