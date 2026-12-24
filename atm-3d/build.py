import json
from pathlib import Path

BASE = Path("/data/user/0/ai.antigem/files/home/CopyZootopia-Engine/copy-zootopia-hyperframes/atm-3d")
WORDS = json.loads((BASE / "words.json").read_text())

def wt(idx):
    return round(WORDS[idx]["startMs"] / 1000.0, 3)

TOTAL_DUR = 59.83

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

# 28 crisp Lockopia 3D camera cuts (all hosts & builders cleanly framed!)
SHOTS = [
    (0.0,     wt(7),   [1.15, 1.52, 2.38],  [0.25, 1.32, 0.15],  [0.92, 1.48, 2.04],  [0.25, 1.32, 0.15], 46),
    (wt(7),   wt(14),  [2.55, 2.18, 6.9],   [0.0, 1.85, -0.35],  [2.15, 1.98, 6.0],   [0.0, 1.75, -0.35], 50),
    (wt(14),  wt(21),  [-1.65, 1.62, 3.15], [0.05, 1.3, 0.15],   [-1.25, 1.55, 2.65], [0.05, 1.3, 0.1],   46),
    (wt(21),  wt(28),  [2.15, 1.72, 3.5],   [0.0, 1.18, -0.2],   [1.65, 1.58, 2.95],  [0.0, 1.18, -0.25], 46),
    (wt(28),  wt(37),  [4.3, 5.4, 5.4],     [-0.2, 1.0, -0.35],  [3.5, 4.7, 4.6],     [-0.2, 1.0, -0.35], 48),
    (wt(37),  wt(42),  [-0.8, 1.18, 2.45],  [0.0, 0.95, -0.35],  [0.55, 1.12, 2.15],  [0.0, 0.95, -0.35], 44),
    (wt(42),  wt(51),  [5.2, 2.45, 7.9],    [0.15, 1.0, 2.1],    [4.4, 2.15, 6.9],    [0.15, 1.0, 2.45],  48),
    (wt(51),  wt(57),  [-3.4, 0.85, 5.2],   [0.0, 0.72, 2.4],    [-2.95, 0.92, 5.6],  [0.0, 0.72, 2.6],   46),
    (wt(57),  wt(65),  [2.55, 1.58, 6.1],   [0.0, 1.0, 1.65],    [1.95, 1.48, 5.3],   [0.0, 1.0, 1.25],   46),
    (wt(65),  wt(72),  [3.2, 1.78, 4.4],    [0.68, 1.15, 0.15],  [2.7, 1.68, 3.85],   [0.58, 1.15, 0.1],  46),
    (wt(72),  wt(81),  [-2.6, -0.05, 4.2],  [0.0, -0.52, -0.2],  [-1.35, -0.1, 3.45], [0.0, -0.52, -0.2], 46),
    (wt(81),  wt(86),  [2.1, -0.18, 3.0],   [0.0, -0.58, -0.2],  [1.25, -0.25, 2.45], [0.0, -0.58, -0.2], 42),
    (wt(86),  wt(95),  [1.65, 1.48, 3.1],   [0.0, 1.05, 0.0],    [1.2, 1.38, 2.55],   [0.0, 1.05, 0.0],   44),
    (wt(95),  wt(101), [-1.05, 1.32, 2.35], [0.05, 1.05, 0.0],   [-0.65, 1.26, 2.0],  [0.1, 1.05, 0.0],   42),
    (wt(101), wt(112), [0.55, 1.22, 2.35],  [0.0, 1.02, 0.0],    [-0.25, 1.16, 1.95], [0.0, 1.02, 0.0],   42),
    (wt(112), wt(115), [-0.45, 1.18, 2.0],  [0.0, 1.02, 0.0],    [0.3, 1.12, 1.75],   [0.0, 1.02, 0.0],   42),
    (wt(115), wt(122), [0.75, 1.25, 2.2],   [0.0, 1.02, 0.0],    [0.25, 1.18, 1.85],  [0.0, 1.02, 0.0],   42),
    (wt(122), wt(130), [2.6, 1.62, 3.95],   [0.72, 1.2, 0.15],   [2.15, 1.54, 3.4],   [0.65, 1.2, 0.12],  48),
    (wt(130), wt(139), [-2.35, 2.02, 4.05], [0.0, 1.22, 0.0],    [-1.85, 1.78, 3.45], [0.0, 1.22, 0.0],   46),
    (wt(139), wt(146), [0.35, 1.6, 2.1],    [0.0, 1.48, 0.42],   [-0.2, 1.56, 1.8],   [0.0, 1.48, 0.42],  40),
    (wt(146), wt(152), [0.65, 1.22, 2.5],   [0.0, 0.92, -0.35],  [-0.3, 1.16, 2.1],   [0.0, 0.92, -0.35], 44),
    (wt(152), wt(160), [2.35, 1.58, 3.25],  [0.3, 1.12, -0.1],   [1.75, 1.48, 2.75],  [0.25, 1.12, -0.1], 45),
    (wt(160), wt(170), [0.75, 1.4, 1.55],   [0.3, 1.22, 0.24],   [0.52, 1.34, 1.32],  [0.3, 1.22, 0.24],  44),
    (wt(170), wt(176), [-0.5, 1.44, 2.1],   [0.3, 1.22, 0.24],   [0.15, 1.36, 1.75],  [0.3, 1.22, 0.24],  44),
    (wt(176), wt(184), [0.85, 1.42, 1.6],   [0.3, 1.22, 0.24],   [0.58, 1.36, 1.3],   [0.3, 1.22, 0.24],  42),
    (wt(184), wt(191), [1.35, 1.52, 2.35],  [0.3, 1.22, 0.24],   [0.85, 1.42, 1.95],  [0.3, 1.22, 0.24],  44),
    (wt(191), wt(198), [4.3, 4.9, 6.4],     [0.3, 1.35, -0.25],  [3.15, 2.35, 5.7],   [0.3, 1.3, -0.1],   50),
    (wt(198), TOTAL_DUR,[2.6, 1.98, 5.2],   [0.2, 1.25, 0.0],    [1.15, 1.52, 2.35],  [0.28, 1.32, 0.15], 46),
]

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
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1080px; height: 1920px; overflow: hidden; background: #6eb8eb;
        font-family: "Liberation Sans", "DejaVu Sans", "Arial Black", Arial, sans-serif;
      }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
      .clip {{ position: absolute; inset: 0; }}
      #glcanvas {{ display: block; width: 1080px; height: 1920px; }}
      #vignette {{
        position: absolute; inset: 0; pointer-events: none; z-index: 15;
        background: radial-gradient(ellipse 75% 65% at 50% 46%, rgba(0,0,0,0) 52%, rgba(8,12,20,0.34) 100%);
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
      <div id="stage" class="clip" data-start="0" data-duration="{TOTAL_DUR}" data-track-index="0">
        <canvas id="glcanvas" width="1080" height="1920"></canvas>
      </div>
      <div id="vignette"></div>
      <div id="rtag"></div>
      <div id="lcd"><div class="k" id="lcd-k"></div><div class="v" id="lcd-v"></div></div>
      <div id="caption-layer" class="clip" data-start="0" data-duration="{TOTAL_DUR}" data-track-index="10">why doesn't anyone</div>
      <audio id="voice-track" src="./voice.mp3" data-start="0" data-duration="{TOTAL_DUR}" data-volume="1.0" data-track-index="20"></audio>
      <audio id="sfx-crowbar" src="./sfx/crack.mp3" data-start="0.02" data-duration="1.2" data-volume="0.55" data-track-index="21"></audio>
      <audio id="sfx-vault" src="./sfx/whoosh.mp3" data-start="{wt(28)}" data-duration="0.27" data-volume="0.45" data-track-index="22"></audio>
      <audio id="sfx-snap" src="./sfx/boom.mp3" data-start="{wt(59)}" data-duration="1.2" data-volume="0.6" data-track-index="23"></audio>
      <audio id="sfx-bolts" src="./sfx/thud.ogg" data-start="{wt(72)}" data-duration="0.5" data-volume="0.55" data-track-index="24"></audio>
      <audio id="sfx-glass" src="./sfx/crack.mp3" data-start="{wt(112)}" data-duration="1.1" data-volume="0.65" data-track-index="25"></audio>
      <audio id="sfx-pins" src="./sfx/click.ogg" data-start="{wt(116)}" data-duration="0.44" data-volume="0.65" data-track-index="26"></audio>
      <audio id="sfx-ink" src="./sfx/boom.mp3" data-start="{wt(147)}" data-duration="1.1" data-volume="0.55" data-track-index="27"></audio>
      <audio id="sfx-skim" src="./sfx/click.ogg" data-start="{wt(166)}" data-duration="0.44" data-volume="0.5" data-track-index="28"></audio>
      <audio id="sfx-emi" src="./sfx/whoosh.mp3" data-start="{wt(184)}" data-duration="0.27" data-volume="0.58" data-track-index="29"></audio>
    </div>

    <script type="module">
      import * as THREE from "./vendor/three.module.js";

      const CAPS = {json.dumps(cap_pages)};
      const SHOTS = {json.dumps(SHOTS)};
      const RTAGS = {json.dumps(RTAGS)};
      const COUNTERS = {json.dumps(COUNTERS)};
      const T = {{
        pryStart: {wt(14)}, pryEnd: {wt(28)},
        vaultIn: {wt(28)}, vaultOut: {wt(42)},
        truckIn: {wt(42)}, truckOut: {wt(72)}, snapAt: {wt(58)},
        subIn: {wt(72)}, subOut: {wt(86)},
        torchIn: {wt(86)}, torchOut: {wt(101)},
        glassIn: {wt(101)}, glassBreak: {wt(112)}, pinsAt: {wt(115)}, jamAt: {wt(122)}, glassOut: {wt(130)},
        vibeIn: {wt(130)}, vibeOut: {wt(146)},
        inkIn: {wt(146)}, inkBurst: {wt(148)}, inkOut: {wt(160)},
        skimIn: {wt(160)}, rfIn: {wt(169)}, cardIn: {wt(176)}, emiIn: {wt(184)}, skimOut: {wt(191)},
        loopIn: {wt(191)}
      }};

      // Tier 4 & 6: WebGLRenderer with AA, soft PCF shadows, ACES Filmic tone mapping!
      const canvas = document.getElementById("glcanvas");
      const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, preserveDrawingBuffer: true }});
      renderer.setSize(1080, 1920, false);
      renderer.setPixelRatio(1);
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.04;
      renderer.outputColorSpace = THREE.SRGBColorSpace;

      const scene = new THREE.Scene();
      const skyColor = new THREE.Color("#73bfee");
      scene.background = skyColor;
      scene.fog = new THREE.Fog("#9fd2f2", 14, 42);
      const camera = new THREE.PerspectiveCamera(46, 1080 / 1920, 0.1, 80);

      // 3-step Lockopia toon gradient ramp
      const gradData = new Uint8Array([92,92,92,255, 185,185,185,255, 255,255,255,255]);
      const toonGrad = new THREE.DataTexture(gradData, 3, 1, THREE.RGBAFormat);
      toonGrad.minFilter = THREE.NearestFilter; toonGrad.magFilter = THREE.NearestFilter; toonGrad.needsUpdate = true;

      const inkMat = new THREE.MeshBasicMaterial({{ color: 0x0d0f14, side: THREE.BackSide }});
      const toonMat = (color, opts = {{}}) => {{
        const {{ noShadow, ...rest }} = opts;
        return new THREE.MeshToonMaterial({{ color, gradientMap: toonGrad, ...rest }});
      }};
      function cel(geo, color, thick = 1.04, opts = {{}}) {{
        const {{ noShadow, ...rest }} = opts;
        const g = new THREE.Group();
        const m = new THREE.Mesh(geo, toonMat(color, rest));
        m.castShadow = !noShadow; m.receiveShadow = true; g.add(m);
        if (thick > 1.0) {{
          const o = new THREE.Mesh(geo, inkMat); o.scale.setScalar(thick); g.add(o);
        }}
        return g;
      }}

      // Tier 1: Three-point lighting (key sun + hemisphere bounce + cool rim backlight!)
      const hemi = new THREE.HemisphereLight(0xdff2ff, 0x7c7466, 1.05); scene.add(hemi);
      const sun = new THREE.DirectionalLight(0xfff4df, 2.05);
      sun.position.set(8, 13, 9);
      sun.castShadow = true;
      sun.shadow.mapSize.set(1024, 1024);
      sun.shadow.camera.left = -9; sun.shadow.camera.right = 9;
      sun.shadow.camera.top = 9; sun.shadow.camera.bottom = -9;
      sun.shadow.bias = -0.0008;
      scene.add(sun);
      const rim = new THREE.DirectionalLight(0x88ccff, 0.85);
      rim.position.set(-7, 6, -8); scene.add(rim);
      const alarmLight = new THREE.PointLight(0xff2e44, 0, 14);
      alarmLight.position.set(0, 3.2, 2.2); scene.add(alarmLight);

      // Tier 2: Procedural surface textures (asphalt speckle, concrete grain, brushed steel, signage, faces!)
      function makeSpeckleTex(base, dots, size = 256, repeat = [4, 4]) {{
        const c = document.createElement("canvas"); c.width = c.height = size;
        const gx = c.getContext("2d"); gx.fillStyle = base; gx.fillRect(0, 0, size, size);
        let s = 42; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
        for (const [col, n] of dots) {{
          gx.fillStyle = col;
          for (let i = 0; i < n; i++) gx.fillRect(rnd()*size, rnd()*size, 2+rnd()*2, 2+rnd()*2);
        }}
        const t = new THREE.CanvasTexture(c);
        t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
        t.colorSpace = THREE.SRGBColorSpace; return t;
      }}
      function signTex(text, bg, fg) {{
        const c = document.createElement("canvas"); c.width = 512; c.height = 160;
        const gx = c.getContext("2d"); gx.fillStyle = bg; gx.fillRect(0, 0, 512, 160);
        gx.fillStyle = fg; gx.font = "900 72px sans-serif"; gx.textAlign = "center"; gx.textBaseline = "middle";
        gx.fillText(text, 256, 82);
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
      }}
      function atmScreenTex() {{
        const c = document.createElement("canvas"); c.width = 256; c.height = 192;
        const gx = c.getContext("2d");
        gx.fillStyle = "#1d7cc2"; gx.fillRect(0, 0, 256, 192);
        gx.fillStyle = "#95dcf7"; gx.fillRect(22, 22, 150, 22); gx.fillRect(22, 56, 100, 16);
        gx.fillStyle = "#34d399"; gx.fillRect(22, 118, 128, 44);
        gx.strokeStyle = "#0d0f14"; gx.lineWidth = 6; gx.strokeRect(22, 118, 128, 44);
        gx.fillStyle = "#0d0f14"; gx.font = "900 28px sans-serif"; gx.fillText("CASH", 44, 150);
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
      }}
      function gaugeTex() {{
        const c = document.createElement("canvas"); c.width = 256; c.height = 256;
        const gx = c.getContext("2d");
        gx.fillStyle = "#141923"; gx.beginPath(); gx.arc(128, 128, 124, 0, Math.PI*2); gx.fill();
        gx.lineWidth = 24; gx.lineCap = "round";
        gx.strokeStyle = "#22c55e"; gx.beginPath(); gx.arc(128, 128, 92, Math.PI*0.8, Math.PI*1.38); gx.stroke();
        gx.strokeStyle = "#facc15"; gx.beginPath(); gx.arc(128, 128, 92, Math.PI*1.38, Math.PI*1.72); gx.stroke();
        gx.strokeStyle = "#ef4444"; gx.beginPath(); gx.arc(128, 128, 92, Math.PI*1.72, Math.PI*2.2); gx.stroke();
        gx.fillStyle = "#e5e7eb"; gx.font = "900 28px sans-serif"; gx.textAlign = "center";
        gx.fillText("SHOCK", 128, 206);
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
      }}
      function faceTex(kind, mood = "happy") {{
        const c = document.createElement("canvas"); c.width = 256; c.height = 256;
        const gx = c.getContext("2d");
        gx.clearRect(0, 0, 256, 256);
        if (kind === "burglar") {{
          gx.fillStyle = "#151820"; gx.beginPath(); gx.roundRect(28, 86, 200, 56, 28); gx.fill();
        }}
        for (const ex of [90, 166]) {{
          gx.fillStyle = "#fff"; gx.beginPath(); gx.ellipse(ex, 114, 19, 22, 0, 0, Math.PI*2); gx.fill();
          gx.fillStyle = "#0d0f14"; gx.beginPath(); gx.arc(ex, 114, 10, 0, Math.PI*2); gx.fill();
          if (kind !== "burglar") {{
            gx.strokeStyle = "#0d0f14"; gx.lineWidth = 9; gx.lineCap = "round";
            gx.beginPath(); gx.moveTo(ex-22, 76); gx.lineTo(ex+22, mood === "wow" ? 64 : 78); gx.stroke();
          }}
        }}
        gx.strokeStyle = "#0d0f14"; gx.lineWidth = 9; gx.lineCap = "round";
        if (mood === "wow") {{
          gx.fillStyle = "#1e1a20"; gx.beginPath(); gx.ellipse(128, 182, 22, 26, 0, 0, Math.PI*2); gx.fill(); gx.stroke();
        }} else {{
          gx.beginPath(); gx.arc(128, 160, 34, Math.PI*0.14, Math.PI*0.86); gx.stroke();
        }}
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
      }}

      const asphaltTex = makeSpeckleTex("#4e5560", [["rgba(25,28,34,0.45)", 1400], ["rgba(180,185,195,0.22)", 800]], 256, [10, 4]);
      const concTex = makeSpeckleTex("#cdc8bd", [["rgba(110,105,95,0.22)", 900], ["rgba(245,242,235,0.3)", 500]], 256, [8, 3]);
      const vaultTex = makeSpeckleTex("#64707e", [["rgba(30,35,44,0.22)", 700], ["rgba(210,220,235,0.18)", 500]], 256, [2, 3]);

      // ENVIRONMENT
      const road = new THREE.Mesh(new THREE.PlaneGeometry(40, 14), toonMat(0xffffff, {{ map: asphaltTex }}));
      road.rotation.x = -Math.PI/2; road.position.set(0, -0.02, 5.2); road.receiveShadow = true; scene.add(road);
      for (let x = -12; x <= 12; x += 3.2) {{
        const st = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.16), toonMat(0xf2be35));
        st.rotation.x = -Math.PI/2; st.position.set(x, -0.008, 5.2); scene.add(st);
      }}
      const sidewalk = cel(new THREE.BoxGeometry(18, 0.9, 5.6), 0xffffff, 1.008, {{ map: concTex }});
      sidewalk.position.set(0, -0.46, -0.2); scene.add(sidewalk);

      const subCore = cel(new THREE.BoxGeometry(4.4, 1.15, 0.9), 0x8f8c83, 1.02);
      subCore.position.set(0, -0.58, -0.95); scene.add(subCore);
      for (const rx of [-1.2,-0.4,0.4,1.2]) {{
        const rb = cel(new THREE.CylinderGeometry(0.032, 0.032, 1.05, 8), 0x8e4c32, 1.1);
        rb.position.set(rx, -0.55, -0.48); scene.add(rb);
      }}
      const backWall = cel(new THREE.BoxGeometry(16, 4.7, 0.45), 0xe6dfd2, 1.008);
      backWall.position.set(0, 2.25, -2.15); scene.add(backWall);
      for (const cx of [-4.2,-1.9,1.9,4.2]) {{
        const col = cel(new THREE.BoxGeometry(0.55, 4.7, 0.65), 0xf3eee4, 1.025);
        col.position.set(cx, 2.25, -1.65); scene.add(col);
      }}
      for (const wx of [-3.05,3.05]) {{
        const win = cel(new THREE.BoxGeometry(1.65, 2.8, 0.08), 0x5c94b8, 1.02);
        win.position.set(wx, 1.95, -1.85); scene.add(win);
      }}
      const header = cel(new THREE.BoxGeometry(9.6, 0.72, 0.85), 0x1e5e46, 1.015);
      header.position.set(0, 3.85, -1.45); scene.add(header);
      const bankSign = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 1.1), new THREE.MeshBasicMaterial({{ map: signTex("CITY BANK", "#1e5e46", "#f7f4eb") }}));
      bankSign.position.set(0, 3.85, -1.01); scene.add(bankSign);
      for (const dx of [-2.05,2.05]) {{
        const dw = cel(new THREE.BoxGeometry(0.22, 2.9, 2.2), 0xdad3c6, 1.02);
        dw.position.set(dx, 1.45, -1.0); scene.add(dw);
      }}

      // Tier 5: Volumetric god-ray light beams + drifting 3D dust motes!
      const rayMat = new THREE.MeshBasicMaterial({{ color: 0xe8f6ff, transparent: true, opacity: 0.11, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }});
      const rays = [];
      for (const rx of [-2.8, 0.0, 2.8]) {{
        const rMesh = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 8.5), rayMat);
        rMesh.position.set(rx, 2.8, 0.8); rMesh.rotation.z = -0.35; scene.add(rMesh); rays.push(rMesh);
      }}
      const moteGeo = new THREE.BufferGeometry();
      const mPos = new Float32Array(90 * 3);
      for (let i = 0; i < 90; i++) {{
        mPos[i*3] = ((i * 1.37) % 10) - 5;
        mPos[i*3+1] = ((i * 0.91) % 4.5);
        mPos[i*3+2] = ((i * 1.73) % 6) - 1;
      }}
      moteGeo.setAttribute("position", new THREE.BufferAttribute(mPos, 3));
      const motes = new THREE.Points(moteGeo, new THREE.PointsMaterial({{ color: 0xffffff, size: 0.07, transparent: true, opacity: 0.55 }}));
      scene.add(motes);

      // SMOOTH ROUNDED ARTICULATED CHARACTER FACTORY (Sphere + Capsule, ZERO CUBES!)
      function makeSmoothChar(kind, mood = "happy") {{
        const isBurg = kind === "burglar", isBuild = kind === "builder";
        const shirt = isBuild ? 0xff7a18 : (isBurg ? 0xf2f4f7 : 0x1d222b);
        const pants = isBuild ? 0x2e4057 : (isBurg ? 0x272e3a : 0x28446b);
        const hat = isBuild ? 0xf8fafc : 0x151820;
        const g = new THREE.Group();

        // Contact shadow disc
        const sh = new THREE.Mesh(new THREE.CircleGeometry(0.45, 24), new THREE.MeshBasicMaterial({{ color: 0x0e1015, transparent: true, opacity: 0.28 }}));
        sh.rotation.x = -Math.PI/2; sh.position.y = 0.008; g.add(sh);

        // Rounded capsule legs + sneakers
        for (const sx of [-0.15, 0.15]) {{
          const leg = cel(new THREE.CapsuleGeometry(0.1, 0.44, 6, 12), pants, 1.08);
          leg.position.set(sx, 0.42, 0); g.add(leg);
          const foot = cel(new THREE.SphereGeometry(0.13, 12, 10), 0x16191f, 1.07);
          foot.scale.set(0.95, 0.58, 1.45); foot.position.set(sx, 0.08, 0.05); g.add(foot);
        }}
        // Smooth tapered capsule torso
        const torso = cel(new THREE.CapsuleGeometry(0.25, 0.36, 8, 16), shirt, 1.055);
        torso.scale.set(1.08, 1.0, 0.72); torso.position.y = 1.04; g.add(torso);
        if (isBurg) {{
          for (const sy of [0.88, 1.04, 1.2]) {{
            const band = cel(new THREE.TorusGeometry(0.245, 0.042, 8, 24), 0x181b22, 1.0);
            band.rotation.x = Math.PI/2; band.scale.set(1.08, 0.72, 1); band.position.y = sy; g.add(band);
          }}
        }}
        if (isBuild) {{
          const stripe = cel(new THREE.TorusGeometry(0.25, 0.032, 8, 24), 0xffe047, 1.0);
          stripe.rotation.x = Math.PI/2; stripe.scale.set(1.08, 0.72, 1); stripe.position.y = 0.88; g.add(stripe);
        }}
        // Articulated capsule arms + rounded hands
        const armL = new THREE.Group(); armL.position.set(-0.32, 1.26, 0); g.add(armL);
        const aLm = cel(new THREE.CapsuleGeometry(0.08, 0.34, 6, 12), isBurg ? 0x181b22 : shirt, 1.09);
        aLm.position.y = -0.22; armL.add(aLm);
        const hL = cel(new THREE.SphereGeometry(0.085, 10, 10), 0xeab48a, 1.08);
        hL.position.y = -0.44; armL.add(hL);

        const armR = new THREE.Group(); armR.position.set(0.32, 1.26, 0); g.add(armR);
        const aRm = cel(new THREE.CapsuleGeometry(0.08, 0.34, 6, 12), isBurg ? 0x181b22 : shirt, 1.09);
        aRm.position.y = -0.22; armR.add(aRm);
        const hR = cel(new THREE.SphereGeometry(0.085, 10, 10), 0xeab48a, 1.08);
        hR.position.y = -0.44; armR.add(hR);

        // True round sphere head + curved transparent spherical face patch (ZERO square edges!)
        const head = cel(new THREE.SphereGeometry(0.26, 24, 20), 0xeab48a, 1.055);
        head.position.y = 1.66; g.add(head);
        const facePatch = new THREE.Mesh(
          new THREE.SphereGeometry(0.268, 20, 16, Math.PI * 0.24, Math.PI * 0.52, Math.PI * 0.26, Math.PI * 0.48),
          new THREE.MeshBasicMaterial({{ map: faceTex(kind, mood), transparent: true, depthWrite: false }})
        );
        facePatch.position.y = 1.66;
        facePatch.rotation.y = 0; // faces +Z with Three.js SphereGeometry phi=PI/2 at +Z
        g.add(facePatch);
        // Ears
        for (const es of [-0.26, 0.26]) {{
          const ear = cel(new THREE.SphereGeometry(0.065, 10, 10), 0xd8a078, 1.08);
          ear.position.set(es, 1.66, 0); g.add(ear);
        }}
        // Curved dome hat (beanie / hard hat / rounded cap bill)
        const dome = cel(new THREE.SphereGeometry(0.275, 22, 12, 0, Math.PI*2, 0, Math.PI*0.54), hat, 1.05);
        dome.position.y = 1.7; g.add(dome);
        if (isBurg) {{
          const cuff = cel(new THREE.TorusGeometry(0.265, 0.048, 8, 24), 0x252b36, 1.0);
          cuff.rotation.x = Math.PI/2; cuff.position.y = 1.72; g.add(cuff);
        }} else if (isBuild) {{
          const brim = cel(new THREE.CylinderGeometry(0.34, 0.34, 0.035, 24), 0xe2e8f0, 1.03);
          brim.position.y = 1.71; g.add(brim);
        }} else {{
          const bill = cel(new THREE.CylinderGeometry(0.21, 0.22, 0.03, 20), 0x1d232d, 1.06);
          bill.scale.set(1.05, 1, 1.25); bill.position.set(0, 1.72, 0.21); bill.rotation.x = 0.08; g.add(bill);
        }}
        g.userData = {{ armL, armR, head }};
        return g;
      }}

      const burglar = makeSmoothChar("burglar"); burglar.position.set(1.25, 0, 0.72); burglar.rotation.y = -0.6; scene.add(burglar);
      const builder = makeSmoothChar("builder"); builder.position.set(-1.5, 0, 0.65); builder.rotation.y = 0.6; builder.visible = false; scene.add(builder);
      const host = makeSmoothChar("host", "happy"); host.position.set(1.5, 0, 0.55); host.rotation.y = -0.55; host.visible = false; scene.add(host);

      // HERO ATM ASSEMBLY
      const atm = new THREE.Group(); scene.add(atm);
      const outer = new THREE.Group(); atm.add(outer);
      for (const [x,y,z,w,h,d,c] of [
        [-0.64,1.15,-0.35,0.14,2.25,1.05,0x1e5e46],
        [ 0.64,1.15,-0.35,0.14,2.25,1.05,0x1e5e46],
        [ 0.0, 2.26,-0.35,1.42,0.16,1.05,0x164634],
      ]) {{ const p = cel(new THREE.BoxGeometry(w,h,d), c, 1.03); p.position.set(x,y,z); outer.add(p); }}
      const doorPivot = new THREE.Group(); doorPivot.position.set(-0.62, 1.38, 0.2); outer.add(doorPivot);
      const frontDoor = new THREE.Group(); frontDoor.position.set(0.62, 0, 0); doorPivot.add(frontDoor);
      frontDoor.add(cel(new THREE.BoxGeometry(1.24, 1.66, 0.11), 0xeef2f5, 1.03));
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.76, 0.54), new THREE.MeshBasicMaterial({{ map: atmScreenTex() }}));
      scr.position.set(0, 0.34, 0.062); frontDoor.add(scr);
      const kp = cel(new THREE.BoxGeometry(0.42, 0.26, 0.04), 0x5c6673, 1.05); kp.position.set(-0.1, -0.18, 0.065); frontDoor.add(kp);
      const slot = cel(new THREE.BoxGeometry(0.26, 0.16, 0.055), 0x27c169, 1.06); slot.position.set(0.32, -0.16, 0.068); frontDoor.add(slot);
      const lip = cel(new THREE.BoxGeometry(0.64, 0.12, 0.04), 0x1d2229, 1.06); lip.position.set(0, -0.56, 0.065); frontDoor.add(lip);

      const crowbar = new THREE.Group(); crowbar.position.set(0.62, 1.32, 0.26);
      const cb = cel(new THREE.CylinderGeometry(0.028, 0.028, 0.95, 12), 0xd93830, 1.1);
      cb.rotation.z = Math.PI/2; cb.position.set(0.46, 0, 0); crowbar.add(cb); scene.add(crowbar);

      const sparks = new THREE.Group();
      for (let i = 0; i < 10; i++) sparks.add(new THREE.Mesh(new THREE.BoxGeometry(0.024,0.024,0.16), new THREE.MeshBasicMaterial({{ color: i%2 ? 0xffd23f : 0xff7a18 }})));
      scene.add(sparks);

      const vault = new THREE.Group(); vault.position.set(0, 0.92, -0.42); atm.add(vault);
      const vL = cel(new THREE.BoxGeometry(0.12,1.72,0.78), 0x58626e, 1.03); vL.position.set(-0.48,0,0); vault.add(vL);
      const vR = cel(new THREE.BoxGeometry(0.12,1.72,0.78), 0x58626e, 1.03); vR.position.set(0.48,0,0); vault.add(vR);
      const vB = cel(new THREE.BoxGeometry(0.92,1.66,0.14), 0x8f8c83, 1.03); vB.position.set(0,0,-0.34); vault.add(vB);
      const vT = cel(new THREE.BoxGeometry(1.08,0.14,0.78), 0x58626e, 1.03); vT.position.set(0,0.82,0); vault.add(vT);
      const vD = cel(new THREE.BoxGeometry(1.08,0.16,0.78), 0x424952, 1.03); vD.position.set(0,-0.82,0); vault.add(vD);

      const vDoorG = new THREE.Group(); vDoorG.position.set(0, 0, 0.41); vault.add(vDoorG);
      const vDoorMat = toonMat(0xffffff, {{ map: vaultTex, transparent: true, opacity: 1 }});
      vDoorG.add(new THREE.Mesh(new THREE.BoxGeometry(0.92, 1.56, 0.11), vDoorMat));
      const dial = cel(new THREE.CylinderGeometry(0.14,0.14,0.06,24), 0x222730, 1.05);
      dial.rotation.x = Math.PI/2; dial.position.set(0,0.12,0.085); vDoorG.add(dial);

      const glassG = new THREE.Group(); glassG.position.set(0,0.12,0.02); vDoorG.add(glassG);
      const glassPlate = cel(new THREE.BoxGeometry(0.46,0.6,0.025), 0x8be2ff, 1.04, {{ transparent: true, opacity: 0.78 }});
      glassG.add(glassPlate);
      const shards = Array.from({{length: 10}}, () => {{ const s = cel(new THREE.BoxGeometry(0.09,0.1,0.02), 0x9ce8ff, 1.07); s.visible = false; glassG.add(s); return s; }});
      const rPins = [];
      for (const py of [-0.22,0.22]) for (const side of [-1,1]) {{
        const p = cel(new THREE.CylinderGeometry(0.04,0.04,0.3,12), 0xe53935, 1.08);
        p.rotation.z = Math.PI/2; p.position.set(side*0.18, py, 0.02); glassG.add(p); rPins.push({{ p, side }});
        const sp = cel(new THREE.CylinderGeometry(0.028,0.028,0.18,10), 0xf2c14e, 1.08);
        sp.rotation.z = Math.PI/2; sp.position.set(side*0.08, py, 0.02); glassG.add(sp);
      }}

      const billMeshes = [];
      for (const cy of [-0.26, 0.14]) {{
        const cas = cel(new THREE.BoxGeometry(0.68,0.26,0.42), 0x2b3139, 1.03);
        cas.position.set(0, cy, -0.05); vault.add(cas);
        for (let b = 0; b < 6; b++) {{
          const bm = new THREE.Mesh(new THREE.BoxGeometry(0.06,0.18,0.16), toonMat(0x52c270));
          bm.position.set(-0.22+b*0.085, cy+0.04, 0.06); vault.add(bm); billMeshes.push(bm);
        }}
      }}
      const inkPuffs = Array.from({{length: 10}}, (_, i) => {{
        const s = cel(new THREE.SphereGeometry(0.12, 16, 14), i%2 ? 0xec1f88 : 0x3a5bff, 1.06, {{ noShadow: true }});
        s.visible = false; vault.add(s); return s;
      }});

      const boltsG = new THREE.Group(); atm.add(boltsG);
      for (const bx of [-0.36,0.36]) for (const bz of [-0.62,-0.22]) {{
        const b = cel(new THREE.CylinderGeometry(0.05,0.05,0.96,12), 0xcfd6de, 1.08); b.position.set(bx,-0.45,bz); boltsG.add(b);
        const w = cel(new THREE.CylinderGeometry(0.05,0.105,0.2,12), 0xff7a18, 1.07); w.position.set(bx,-0.88,bz); boltsG.add(w);
      }}

      const torchG = new THREE.Group();
      const tn = cel(new THREE.CylinderGeometry(0.032,0.032,0.72,12), 0x7d8792, 1.08);
      tn.rotation.x = Math.PI/2; tn.position.z = 0.38; torchG.add(tn);
      const fl = new THREE.Mesh(new THREE.ConeGeometry(0.068,0.32,14), new THREE.MeshBasicMaterial({{ color: 0x4de6ff }}));
      fl.rotation.x = -Math.PI/2; fl.position.z = -0.05; torchG.add(fl); torchG.visible = false; scene.add(torchG);

      const gaugeG = new THREE.Group(); gaugeG.position.set(0,1.52,0.52); gaugeG.visible = false; scene.add(gaugeG);
      const gd = cel(new THREE.CylinderGeometry(0.28,0.28,0.06,24), 0x1b222b, 1.05); gd.rotation.x = Math.PI/2; gaugeG.add(gd);
      const gFace = new THREE.Mesh(new THREE.CircleGeometry(0.26, 28), new THREE.MeshBasicMaterial({{ map: gaugeTex() }}));
      gFace.position.z = 0.034; gaugeG.add(gFace);
      const needle = new THREE.Group(); needle.position.z = 0.045; gaugeG.add(needle);
      const nBar = new THREE.Mesh(new THREE.BoxGeometry(0.026,0.2,0.02), new THREE.MeshBasicMaterial({{ color: 0xff3b3b }}));
      nBar.position.y = 0.085; needle.add(nBar);
      const nPin = new THREE.Mesh(new THREE.CircleGeometry(0.035, 16), new THREE.MeshBasicMaterial({{ color: 0xf8fafc }}));
      nPin.position.z = 0.015; needle.add(nPin);

      const skimG = new THREE.Group(); skimG.position.set(0.32,1.22,0.3); skimG.visible = false; scene.add(skimG);
      const skimBody = cel(new THREE.BoxGeometry(0.3,0.2,0.09), 0x15181f, 1.06); skimG.add(skimBody);
      const bankCard = cel(new THREE.BoxGeometry(0.18,0.02,0.26), 0x2c7be5, 1.06); bankCard.visible = false; skimG.add(bankCard);
      const rfRings = Array.from({{length: 4}}, (_, i) => {{
        const r = new THREE.Mesh(new THREE.TorusGeometry(0.2+i*0.14, 0.02, 8, i%2 ? 6 : 32), new THREE.MeshBasicMaterial({{ color: 0x18e0ff, transparent: true, opacity: 0.92 }}));
        r.position.z = 0.09; r.visible = false; skimG.add(r); return r;
      }});

      const truck = new THREE.Group(); truck.visible = false; scene.add(truck);
      const tBed = cel(new THREE.BoxGeometry(2.05,0.84,3.1), 0xd93b35, 1.025); tBed.position.set(0,0.72,0.8); truck.add(tBed);
      const tCab = cel(new THREE.BoxGeometry(1.9,0.7,1.5), 0xc1302a, 1.025); tCab.position.set(0,1.4,1.15); truck.add(tCab);
      const wheels = [[-1.06,-0.15],[1.06,-0.15],[-1.06,1.75],[1.06,1.75]].map(([wx,wz]) => {{
        const wh = cel(new THREE.CylinderGeometry(0.4,0.4,0.28,24), 0x1d2128, 1.04);
        wh.rotation.z = Math.PI/2; wh.position.set(wx,0.4,wz); truck.add(wh); return wh;
      }});
      const chain = cel(new THREE.CylinderGeometry(0.05,0.05,3.4,10), 0x9aa4af, 1.12);
      chain.rotation.x = Math.PI/2; chain.position.set(0,0.72,-1.65); truck.add(chain);

      const clamp01 = (x) => Math.max(0, Math.min(1, x));
      const ramp = (t, a, b) => clamp01((t - a) / Math.max(0.001, b - a));
      const easeInOut = (k) => k < 0.5 ? 4*k*k*k : 1 - Math.pow(-2*k+2, 3)/2;
      const lerp = (a, b, k) => a + (b - a) * k;

      const capEl = document.getElementById("caption-layer");
      const rtagEl = document.getElementById("rtag");
      const lcdEl = document.getElementById("lcd");
      const lcdK = document.getElementById("lcd-k");
      const lcdV = document.getElementById("lcd-v");

      function renderAt(t) {{
        let cTxt = ""; for (const p of CAPS) if (t >= p.s && t < p.e) {{ cTxt = p.t; break; }}
        capEl.textContent = cTxt;
        let rt = ""; for (const [a,b,txt] of RTAGS) if (t >= a && t < b) {{ rt = txt; break; }}
        rtagEl.textContent = rt; rtagEl.style.opacity = rt ? "1" : "0";
        let lc = null; for (const row of COUNTERS) if (t >= row[0] && t < row[1]) {{ lc = row; break; }}
        if (lc) {{ lcdEl.style.opacity = "1"; lcdK.textContent = lc[2]; lcdV.textContent = lc[3]; lcdV.style.color = lc[4]; }}
        else lcdEl.style.opacity = "0";

        // Time-of-day atmospheric lighting arc
        const isSunset = t >= T.torchIn && t < T.inkIn;
        const isNight = t >= T.inkIn && t < T.loopIn;
        if (isSunset) {{
          skyColor.set("#ef9963"); scene.fog.color.set("#f2ab7d");
          sun.color.set(0xffb878); sun.intensity = 1.75; hemi.intensity = 0.85;
          rayMat.color.set(0xffc996); rayMat.opacity = 0.14;
          alarmLight.intensity = t >= T.vibeIn ? 2.8*(0.5+0.5*Math.sin(t*14)) : 0;
        }} else if (isNight) {{
          skyColor.set("#18213a"); scene.fog.color.set("#1e2948");
          sun.color.set(0x7ca2ec); sun.intensity = 0.85; hemi.intensity = 0.6;
          rayMat.opacity = 0.0;
          alarmLight.intensity = t >= T.emiIn ? 3.5 : 1.4;
        }} else {{
          skyColor.set("#73bfee"); scene.fog.color.set("#9fd2f2");
          sun.color.set(0xfff4df); sun.intensity = 2.05; hemi.intensity = 1.05;
          rayMat.color.set(0xe8f6ff); rayMat.opacity = 0.11;
          alarmLight.intensity = 0;
        }}
        motes.position.y = Math.sin(t * 0.45) * 0.25;
        motes.position.x = Math.cos(t * 0.3) * 0.2;

        let shot = SHOTS[SHOTS.length-1]; for (const s of SHOTS) if (t >= s[0] && t < s[1]) {{ shot = s; break; }}
        const sk = easeInOut(ramp(t, shot[0], shot[1]));
        camera.position.set(lerp(shot[2][0],shot[4][0],sk), lerp(shot[2][1],shot[4][1],sk), lerp(shot[2][2],shot[4][2],sk));
        camera.lookAt(lerp(shot[3][0],shot[5][0],sk), lerp(shot[3][1],shot[5][1],sk), lerp(shot[3][2],shot[5][2],sk));
        camera.fov = shot[6]; camera.updateProjectionMatrix();

        const hideFront = (t >= T.vaultIn && t < T.vaultOut) || (t >= T.torchIn && t < T.skimIn);
        frontDoor.visible = !hideFront;
        const pryOpen = t < T.pryStart ? 0 : (t < T.pryEnd ? ramp(t, T.pryStart, T.pryStart+2.0) : 0);
        doorPivot.rotation.y = -pryOpen * 1.48;

        crowbar.visible = t < T.pryStart + 1.8;
        crowbar.rotation.z = Math.sin(t*14)*0.16 + 0.12;
        const torchOn = t >= T.torchIn && t < T.torchOut;
        const tx = lerp(-0.34, 0.34, ramp(t, T.torchIn, T.torchOut));
        torchG.visible = torchOn; torchG.position.set(tx, 1.08, 0.18);
        const spOn = t < T.pryStart || torchOn;
        sparks.visible = spOn;
        if (spOn) {{
          sparks.position.set(torchOn ? tx : 0.62, torchOn ? 1.08 : 1.32, torchOn ? 0.12 : 0.32);
          sparks.children.forEach((sp, i) => {{
            const cyc = (t*4.5 + i*0.17) % 1, a = i*2.399;
            sp.position.set(Math.cos(a)*cyc*0.4, Math.sin(a)*cyc*0.36, 0.18*cyc);
            sp.rotation.set(a, i, cyc*3);
          }});
        }}

        const vCut = ramp(t,T.vaultIn,T.vaultIn+0.55)*(1-ramp(t,T.vaultOut,T.vaultOut+0.45));
        vR.position.x = 0.48 + vCut*0.55; vDoorG.rotation.y = vCut*1.15;
        // Keep vault steel door completely open/hidden during INK PACKS burst so green->stained bills are visible!
        vDoorG.visible = !(t >= T.inkIn && t < T.inkOut);

        const showTruck = t >= T.truckIn && t < T.subIn;
        truck.visible = showTruck;
        const pull = ramp(t, T.truckIn, T.snapAt), snap = ramp(t, T.snapAt, T.snapAt+0.6);
        truck.position.set(0, 0, 4.1 + pull*1.25);
        wheels.forEach((wh) => wh.rotation.x = t*12);
        chain.position.z = -1.65 + snap*0.9; chain.rotation.x = Math.PI/2 + snap*0.45;
        outer.rotation.x = showTruck ? pull*0.16*(1-snap*0.3) : 0;

        const subCut = ramp(t,T.subIn,T.subIn+0.45)*(1-ramp(t,T.subOut,T.subOut+0.45));
        sidewalk.visible = subCut < 0.7;
        boltsG.visible = subCut > 0.2;

        const gCut = ramp(t,T.glassIn,T.glassIn+0.35)*(1-ramp(t,T.glassOut,T.glassOut+0.35));
        vDoorMat.opacity = 1 - gCut*0.82; glassG.visible = gCut > 0.05;
        const broken = ramp(t, T.glassBreak, T.glassBreak+0.5);
        glassPlate.visible = broken < 0.25;
        shards.forEach((shd, i) => {{
          shd.visible = broken > 0.05;
          shd.position.set(((i%5)-2)*0.1*(1+broken*2.5), (Math.floor(i/5)-0.5)*0.22 - broken*broken*0.9, broken*0.4);
          shd.rotation.set(broken*5+i, broken*3, i);
        }});
        const pf = ramp(t, T.pinsAt, T.pinsAt+0.45);
        rPins.forEach(({{ p, side }}) => p.position.x = side*(0.18 + pf*0.32));
        dial.rotation.z = t >= T.jamAt && t < T.glassOut ? Math.sin(t*20)*0.28 : 0;

        const vibeOn = t >= T.vibeIn && t < T.vibeOut;
        atm.position.x = vibeOn ? Math.sin(t*40)*0.045 : 0;
        gaugeG.visible = vibeOn; needle.rotation.z = lerp(1.1, -1.05, ramp(t,T.vibeIn,T.vibeOut-1.2));

        const inkOn = t >= T.inkIn && t < T.inkOut, inkK = ramp(t,T.inkBurst,T.inkBurst+0.65);
        billMeshes.forEach((bm, i) => bm.material.color.set(inkK > 0.2 ? (i%2 ? 0xec1f88 : 0x3a5bff) : 0x52c270));
        inkPuffs.forEach((ip, i) => {{
          ip.visible = inkOn && inkK > 0.05;
          const a = (i/10)*Math.PI*2;
          ip.position.set(Math.cos(a)*inkK*0.35, Math.sin(a)*inkK*0.28, 0.22+inkK*0.14);
          ip.scale.setScalar(0.55 + inkK*0.85);
        }});

        const skOn = t >= T.skimIn && t < T.skimOut; skimG.visible = skOn;
        skimBody.position.z = (1 - ramp(t,T.skimIn,T.skimIn+1.0))*0.4;
        const cOn = t >= T.cardIn && t < T.skimOut; bankCard.visible = cOn;
        bankCard.position.set(Math.sin(t*48)*0.015, -0.02, 0.25 - ramp(t,T.cardIn,T.cardIn+1.5)*0.22);
        const rfOn = t >= T.rfIn && t < T.skimOut, emiOn = t >= T.emiIn && t < T.skimOut;
        rfRings.forEach((r, i) => {{
          r.visible = rfOn; const cyc = (t*1.4 + i*0.25)%1;
          r.scale.setScalar(0.5 + cyc*1.6); r.material.color.set(emiOn && i%2 ? 0xff7a18 : 0x18e0ff);
          r.rotation.z = emiOn ? t*4+i : 0; r.material.opacity = (1-cyc)*0.92;
        }});

        burglar.visible = t < T.vaultIn || (t >= T.truckIn && t < T.snapAt) || (t >= T.skimIn && t < T.rfIn);
        builder.visible = (t >= T.vaultIn && t < T.truckIn) || (t >= T.subIn && t < T.torchIn) || (t >= T.inkIn && t < T.skimIn);
        host.visible = (t >= T.snapAt && t < T.subIn) || (t >= T.jamAt && t < T.vibeIn) || t >= T.loopIn;
        if (burglar.visible) burglar.userData.armR.rotation.x = Math.sin(t*9)*0.45 - 0.7;
        if (builder.visible) builder.userData.armL.rotation.x = Math.sin(t*6)*0.3 - 0.5;
        if (host.visible) {{
          host.userData.armR.rotation.x = t >= T.loopIn ? -2.2 : Math.sin(t*4)*0.25 - 0.65;
          host.userData.armL.rotation.x = t >= T.loopIn ? -2.2 : 0.1;
        }}
        renderer.render(scene, camera);
      }}

      renderAt(0);
      const tl = gsap.timeline({{ paused: true }});
      const proxy = {{ t: 0 }};
      tl.to(proxy, {{ t: {TOTAL_DUR}, duration: {TOTAL_DUR}, ease: "none", onUpdate: () => renderAt(proxy.t) }}, 0);
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''

out = BASE / "index.html"
out.write_text(HTML)
print(f"Wrote {out} ({len(HTML):,} bytes, {len(SHOTS)} 3D shots, {len(cap_pages)} captions)")
