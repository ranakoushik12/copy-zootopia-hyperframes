"""
Generates atm-blender/index.html for standalone HyperFrames assembly:
overlays Lockopia lowercase black-stroke captions, red-outline floating tags,
diegetic LCD counters, subtle vignette, and word-synced SFX + voiceover
on top of the rendered headless Blender 3D MP4 (blender_3d.mp4).
"""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
WORDS = json.loads((BASE / "words.json").read_text())
TOTAL_DUR = 59.83


def wt(idx: int) -> float:
    return round(WORDS[idx]["startMs"] / 1000.0, 3)


pages, cur = [], []
for i, w in enumerate(WORDS):
    cur.append(w)
    nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
    stop = w["text"].strip()[-1:] in ".,!?;:"
    if (not nxt) or stop or len(cur) >= 3 or (nxt["startMs"] - w["endMs"] >= 240):
        pages.append(cur)
        cur = []

cap_pages = []
for i, g in enumerate(pages):
    s = 0.0 if i == 0 else round(g[0]["startMs"] / 1000.0, 3)
    e = round(pages[i + 1][0]["startMs"] / 1000.0, 3) if i + 1 < len(pages) else TOTAL_DUR
    t = " ".join(x["text"].strip(".,!?;:").lower() for x in g)
    cap_pages.append({"s": s, "e": e, "t": t})

# Lockopia red-outline floating tags (NO box, 1-2s right over revealed mechanism!)
RTAGS = [
    (wt(29),  wt(35),  "SAFE VAULT"),
    (wt(73),  wt(80),  "ANCHOR BOLTS"),
    (wt(88),  wt(94),  "CUTTING TORCH"),
    (wt(108), wt(115), "GLASS RELOCKER"),
    (wt(117), wt(124), "LOCKED 4/4"),
    (wt(132), wt(139), "SHOCK SENSOR"),
    (wt(146), wt(153), "INK PACKS"),
    (wt(162), wt(169), "FAKE SKIMMER"),
    (wt(177), wt(185), "JITTER + EMI"),
]

# Diegetic micro-UI counters
COUNTERS = [
    (wt(57),  wt(72),  "MOVED",  "0.0 mm",    "#4ade80"),
    (wt(87),  wt(101), "TEMP",   "1600°C",    "#ff7a18"),
    (wt(116), wt(130), "PINS",   "4/4 JAM",   "#ef4444"),
    (wt(132), wt(146), "SHOCK",  "9.4 G",     "#ef4444"),
    (wt(184), wt(191), "SIGNAL", "SCRAMBLED", "#ff7a18"),
]

HTML = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1080px; height: 1920px; overflow: hidden; background: #0b0e14;
        font-family: "Liberation Sans", "DejaVu Sans", "Arial Black", Arial, sans-serif;
      }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
      .clip {{ position: absolute; inset: 0; }}
      #blender-vid {{
        position: absolute; inset: 0; width: 1080px; height: 1920px;
        object-fit: cover; z-index: 1;
      }}
      #vignette {{
        position: absolute; inset: 0; pointer-events: none; z-index: 15;
        background: radial-gradient(ellipse 76% 66% at 50% 46%, rgba(0,0,0,0) 56%, rgba(8,10,16,0.34) 100%);
      }}
      #rtag {{
        position: absolute; left: 50%; top: 18%; transform: translate(-50%, -50%);
        font-weight: 900; font-size: 62px; letter-spacing: 0.03em;
        color: #fff; -webkit-text-stroke: 16px #d92626; paint-order: stroke fill;
        text-shadow: 0 8px 18px rgba(0,0,0,0.45); white-space: nowrap;
        pointer-events: none; z-index: 30; opacity: 0;
      }}
      #lcd {{
        position: absolute; right: 54px; top: 96px;
        background: rgba(14,18,26,0.92); border: 6px solid #0e1015;
        border-radius: 18px; padding: 14px 24px; color: #fff;
        box-shadow: 0 8px 0 rgba(14,16,21,0.55); pointer-events: none;
        z-index: 28; opacity: 0; text-align: right;
      }}
      #lcd .k {{ font-size: 22px; color: #9ca3af; letter-spacing: 0.1em; font-weight: 800; }}
      #lcd .v {{ font-size: 44px; font-weight: 900; line-height: 1.05; }}
      #caption-layer {{
        position: absolute; left: 6%; right: 6%; top: 72%; bottom: auto; height: auto;
        transform: translateY(-50%); text-align: center;
        font-weight: 900; font-size: 66px; line-height: 1.06; letter-spacing: -0.01em;
        text-transform: lowercase; color: #fff;
        -webkit-text-stroke: 15px #0b0d12; paint-order: stroke fill;
        text-shadow: 0 7px 14px rgba(0,0,0,0.48);
        z-index: 40; pointer-events: none;
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL_DUR}" data-width="1080" data-height="1920" data-fps="30">
      <video id="blender-vid" src="./blender_3d.mp4" data-start="0" data-duration="{TOTAL_DUR}" data-track-index="0" muted playsinline></video>
      <div id="vignette"></div>
      <div id="rtag"></div>
      <div id="lcd"><div class="k" id="lcd-k"></div><div class="v" id="lcd-v"></div></div>
      <div id="caption-layer" class="clip" data-start="0" data-duration="{TOTAL_DUR}" data-track-index="10">why doesn't anyone</div>

      <audio id="voice-track" src="./voice.mp3" data-start="0" data-duration="{TOTAL_DUR}" data-volume="1.0" data-track-index="20"></audio>
      <audio id="sfx-crowbar" src="./sfx/crack.mp3" data-start="0.02" data-duration="1.2" data-volume="0.55" data-track-index="21"></audio>
      <audio id="sfx-vault" src="./sfx/whoosh.mp3" data-start="{wt(28)}" data-duration="0.27" data-volume="0.45" data-track-index="22"></audio>
      <audio id="sfx-snap" src="./sfx/boom.mp3" data-start="{wt(59)}" data-duration="1.2" data-volume="0.60" data-track-index="23"></audio>
      <audio id="sfx-bolts" src="./sfx/thud.ogg" data-start="{wt(72)}" data-duration="0.5" data-volume="0.55" data-track-index="24"></audio>
      <audio id="sfx-glass" src="./sfx/crack.mp3" data-start="{wt(112)}" data-duration="1.1" data-volume="0.65" data-track-index="25"></audio>
      <audio id="sfx-pins" src="./sfx/click.ogg" data-start="{wt(116)}" data-duration="0.44" data-volume="0.65" data-track-index="26"></audio>
      <audio id="sfx-ink" src="./sfx/boom.mp3" data-start="{wt(147)}" data-duration="1.1" data-volume="0.55" data-track-index="27"></audio>
      <audio id="sfx-skim" src="./sfx/click.ogg" data-start="{wt(166)}" data-duration="0.44" data-volume="0.50" data-track-index="28"></audio>
      <audio id="sfx-emi" src="./sfx/whoosh.mp3" data-start="{wt(184)}" data-duration="0.27" data-volume="0.58" data-track-index="29"></audio>
    </div>

    <script>
      const CAPS = {json.dumps(cap_pages)};
      const RTAGS = {json.dumps(RTAGS)};
      const COUNTERS = {json.dumps(COUNTERS)};
      const capEl = document.getElementById("caption-layer");
      const rtagEl = document.getElementById("rtag");
      const lcdEl = document.getElementById("lcd");
      const lcdK = document.getElementById("lcd-k");
      const lcdV = document.getElementById("lcd-v");

      function updateOverlays(t) {{
        let capTxt = "";
        for (let i = 0; i < CAPS.length; i++) {{
          if (t >= CAPS[i].s && t < CAPS[i].e) {{ capTxt = CAPS[i].t; break; }}
        }}
        capEl.textContent = capTxt;

        let tag = null;
        for (const r of RTAGS) {{
          if (t >= r[0] && t < r[1]) {{ tag = r; break; }}
        }}
        if (tag) {{
          rtagEl.textContent = tag[2];
          const p = Math.min(1, (t - tag[0]) / 0.14);
          const sc = 0.72 + 0.28 * (1 - Math.pow(1 - p, 3));
          rtagEl.style.opacity = String(p);
          rtagEl.style.transform = `translate(-50%, -50%) scale(${{sc.toFixed(3)}})`;
        }} else {{
          rtagEl.style.opacity = "0";
        }}

        let ctr = null;
        for (const c of COUNTERS) {{
          if (t >= c[0] && t < c[1]) {{ ctr = c; break; }}
        }}
        if (ctr) {{
          lcdEl.style.opacity = "1";
          lcdK.textContent = ctr[2];
          lcdV.textContent = ctr[3];
          lcdV.style.color = ctr[4];
        }} else {{
          lcdEl.style.opacity = "0";
        }}
      }}

      window.__hyperframesSeek = (t) => updateOverlays(t);
      window.__renderAtTime = (t) => updateOverlays(t);
      updateOverlays(0);
      const vid = document.getElementById("blender-vid");
      let lastT = -1;
      function tick() {{
        const t = vid ? vid.currentTime : 0;
        if (Math.abs(t - lastT) > 0.005) {{ lastT = t; updateOverlays(t); }}
        requestAnimationFrame(tick);
      }}
      requestAnimationFrame(tick);
    </script>
  </body>
</html>
'''

(BASE / "index.html").write_text(HTML)
print(f"Wrote {BASE / 'index.html'} ({len(cap_pages)} caption chunks, {len(RTAGS)} tags, {len(COUNTERS)} counters)")
