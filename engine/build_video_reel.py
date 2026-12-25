#!/usr/bin/env python3
"""מנוע סרטוני ספק – גרסה 1 (21.12.2026)
בונה ריל 9:16 מסרטון ספק לפי ערכת מותג, מפת קטעים ותסריט מאושר.
שימוש: python3 build_video_reel.py spec.json
"""
import json, os, subprocess, sys, zlib, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
spec = json.load(open(sys.argv[1]))
sys.path.insert(0, spec['kit_dir'])
import kit
from kit import W, H, KIT
WD = spec['workdir']; os.makedirs(WD, exist_ok=True); FPS = 30
LAYOUT = spec.get('layout', 'full')
SW, SH = map(int, subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x', spec['src']]).decode().strip().split('x'))
VH = spec.get('vh') or int(W * SH / SW) // 2 * 2  # vh: גובה פס הווידאו כשחותכים את המקור ליחס אחר (עם crop תואם)
if LAYOUT in ('square', 'frame'):  # פריסה ב: הסרטון ברוחב מלא במרכז
    SQ_Y = 560 if VH >= 1000 else 680
    SQ_Y = spec.get('sq_y', SQ_Y)
    HOOK_Y = spec.get('hook_y', SQ_Y - 330); CAP_Y = SQ_Y + VH + spec.get('cap_gap', 60)
else:
    SQ_Y = 0; HOOK_Y = spec.get('hook_y', 300); CAP_Y = 1560
ACC = '0x%02X%02X%02X' % KIT['fire']  # צבע המבטא של החנות
def run(c): subprocess.run(c, shell=True, check=True)

# ---------- שכבות טקסט ----------
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def png(img, name): p = f'{WD}/{name}.png'; img.save(p); return p
def layer_caption(txt):
    im = blank(); kit.caption(im, txt, CAP_Y); return im
def layer_hook(l1, l2, size=92, y=None):
    y = HOOK_Y if y is None else y
    a, b = blank(), blank()
    kit.shadow_text(a, (W//2, y), l1, kit.head(size), KIT['white'])
    kit.shadow_text(b, (W//2, y + int(size * 1.22)), l2, kit.head(size), KIT['fire'])
    return a, b
def layer_brand():
    im = blank(); kit.brand_tag(im); return im
def gradient():
    im = blank(); d = ImageDraw.Draw(im)
    for i in range(560): d.line([(0, i), (W, i)], fill=(0, 0, 0, int(150 * (1 - i / 560))))
    for i in range(520): d.line([(0, H - i), (W, H - i)], fill=(0, 0, 0, int(160 * (1 - i / 520))))
    return im

# ---------- קטעים ----------
parts = []; durs = []
grad = png(gradient(), 'grad')
for i, s in enumerate(spec['segments']):
    if 'image' in s: s['t'] = [0, s['dur']]  # תמונת מוצר עם זום איטי (layout full): image, dur, cx, y0, h
    a, srcd = s['t'][0], s['t'][1] - s['t'][0]
    sp = s.get('speed', 1.0); d = round(srcd / sp * FPS) / FPS
    pts = f"setpts=PTS/{sp}," if sp != 1.0 else ""
    if LAYOUT in ('square', 'frame'):  # פריסה ב: וידאו מרובע במרכז, רקע מטושטש, קווים כתומים
        vy = SQ_Y
        crop = f"crop={s['crop']}," if s.get('crop') else ""  # חיתוך להסתרת כתוביות ספק (w:h:x:y)
        vf = (f"[0:v]{pts}{crop}split[a][b];[a]scale={H}:{H},crop={W}:{H},boxblur=40:2,eq=brightness=-0.35,setsar=1[bg];"
              f"[b]scale={W}:{VH}:flags=lanczos,unsharp=5:5:0.6,eq=contrast=1.06:saturation=1.12,setsar=1[fg];"
              f"[bg][fg]overlay=0:{vy},drawbox=x=0:y={vy-6}:w=iw:h=6:color={ACC}:t=fill,drawbox=x=0:y={vy+VH}:w=iw:h=6:color={ACC}:t=fill,fps={FPS}[v1]")
        ins = f'-ss {a} -t {srcd} -i "{spec["src"]}"'; fc = vf; last = 'v1'; k = 1
    else:
        z = s.get('zoom', 1.0); ch = int(SH / z) // 2 * 2; cw = int(ch * 9 / 16) // 2 * 2
        x0 = max(0, min(SW - cw, s.get('cx', SW // 2) - cw // 2)); y0 = s.get('y0', 0)
        vf = f"{pts}crop={cw}:{ch}:{x0}:{y0},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7,eq=contrast=1.06:saturation=1.12,fps={FPS},setsar=1"
        ins = f'-ss {a} -t {srcd} -i "{spec["src"]}" -loop 1 -t {d} -i {grad}'
        fc = f"[0:v]{vf}[v0];[v0][1:v]overlay=0:0[v1]"; last = 'v1'; k = 2
    if 'image' in s:
        iw, ih = Image.open(s['image']).size; ih2 = s.get('h', ih); iwc = int(ih2 * 9 / 16) // 2 * 2; ix = max(0, min(iw - iwc, s.get('cx', iw // 2) - iwc // 2))
        ins = f'-framerate {FPS} -loop 1 -t {d} -i "{s["image"]}" -loop 1 -t {d} -i {grad}'
        fc = (f"[0:v]crop={iwc}:{ih2//2*2}:{ix}:{s.get('y0', 0)},scale={2*W}:{2*H}:flags=lanczos,zoompan=z='1+0.07*on/({d}*{FPS})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
              f"eq=contrast=1.04:saturation=1.08,setsar=1[v0];[v0][1:v]overlay=0:0[v1]"); last = 'v1'; k = 2
    if 'hook' in s:
        h1, h2 = layer_hook(*s['hook'], size=s.get('hook_size', 92), y=s.get('hook_y'))
        hold = s.get('hook_hold', False)
        for j, (im, st) in enumerate(((h1, 0.05), (h2, 0.45))):
            ins += f' -loop 1 -t {d} -i {png(im, f"hook{i}_{j}")}'
            if hold: fc += f";[{last}][{k}:v]overlay=0:0[o{k}]"
            else: fc += f";[{k}:v]format=rgba,fade=t=in:st={st}:d=0.25:alpha=1[h{k}];[{last}][h{k}]overlay=0:'50*max(0\\,1-(t-{st})/0.25)'[o{k}]"
            last = f'o{k}'; k += 1
    if s.get('cap'):
        ins += f' -loop 1 -t {d} -i {png(layer_caption(s["cap"]), f"cap{i}")}'
        if s.get('cap_hold'): fc += f";[{last}][{k}:v]overlay=0:0[o{k}]"
        else: fc += f";[{k}:v]format=rgba,fade=t=in:st=0.08:d=0.22:alpha=1[c{k}];[{last}][c{k}]overlay=0:'60*max(0\\,1-(t-0.08)/0.22)'[o{k}]"
        last = f'o{k}'; k += 1
    o = f'{WD}/seg{i}.mp4'
    run(f'ffmpeg -v error -y {ins} -filter_complex "{fc}" -map "[{last}]" -t {d} -r {FPS} -an -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {o}')
    parts.append(o); durs.append(d)

# ---------- כרטיס קריאה לפעולה וכרטיס עקיבה ----------
lastframe = f'{WD}/lastframe.png'
if 'card_bg_t' in spec: run(f'ffmpeg -v error -y -ss {spec["card_bg_t"]} -i "{spec["src"]}" -frames:v 1 -vf "crop={int(SH*9/16)//2*2}:{SH}:{max(0,min(SW-int(SH*9/16),spec.get("card_bg_cx",SW//2)-int(SH*9/32)))}:0,scale={W}:{H}" {lastframe}')
else: run(f'ffmpeg -v error -y -sseof -0.1 -i {parts[-1]} -frames:v 1 {lastframe}')
bg = Image.open(lastframe).convert('RGB').filter(ImageFilter.GaussianBlur(30)).convert('RGBA')
bg.alpha_composite(Image.new('RGBA', (W, H), KIT['night'] + (185,)))
def card(lines, name, comment_icon=False):
    im = bg.copy(); y = 760
    for txt, col, size in lines:
        kit.shadow_text(im, (W // 2, y), txt, kit.head(size), col); y += int(size * 1.35)
    if comment_icon:
        d = ImageDraw.Draw(im); cx, cy = W // 2, 600
        d.rounded_rectangle([cx - 70, cy - 55, cx + 70, cy + 45], 30, fill=KIT['fire']); d.polygon([(cx + 20, cy + 40), (cx + 50, cy + 40), (cx + 45, cy + 80)], fill=KIT['fire'])
        for dx in (-35, 0, 35): d.ellipse([cx + dx - 9, cy - 14, cx + dx + 9, cy + 4], fill=KIT['white'])
    return png(im, name)
if spec.get('cta_mode') == 'site':  # טיקטוק: אין אוטומציית הודעות, מפנים לכתובת האתר
    cta = card([('הכתובת להקלדה', KIT['white'], 84), (spec['site'], KIT['fire'], 58)], 'cta')
else:
    cta = card([(f'כתבו "{spec["keyword"]}" בתגובות', KIT['white'], 84), ('ותקבלו קישור', KIT['fire'], 88), ('בהודעה פרטית', KIT['fire'], 88)], 'cta', True)
fol = card([('אהבתם?', KIT['white'], 96), ('תעקבו אחרינו', KIT['fire'], 88), ('לעוד תוכן מעניין', KIT['fire'], 88)], 'follow')
for name, p, d in (('cta', cta, spec.get('cta_dur', 3.0)), ('follow', fol, spec.get('follow_dur', 3.0))):
    o = f'{WD}/{name}.mp4'
    run(f'ffmpeg -v error -y -framerate {FPS} -loop 1 -t {d} -i {p} -vf "zoompan=z=\'1+0.04*on/({d}*{FPS})\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d=1:s={W}x{H}:fps={FPS},fade=t=in:st=0:d=0.2" -t {d} -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {o}')
    parts.append(o); durs.append(d)

# ---------- חיבור, תגית מותג ופס התקדמות ----------
with open(f'{WD}/list.txt', 'w') as f:
    for p in parts: f.write(f"file '{p}'\n")
total = sum(durs); brand = png(layer_brand(), 'brand')
run(f'ffmpeg -v error -y -f concat -safe 0 -i {WD}/list.txt -loop 1 -t {total} -i {brand} -filter_complex '
    f'"color=c={ACC}:s={W}x10:r={FPS}[bar];[0:v][1:v]overlay=0:0,drawbox=x=0:y=0:w=iw:h=10:color=white@0.25:t=fill[b];'
    f'[b][bar]overlay=x=\'W-W*t/{total}\':y=0:shortest=1[v]" -map "[v]" -t {total} -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p {WD}/silent.mp4')

# ---------- מוזיקה מקורית (מהסקיל supplier-image-reel), שונה בכל סרטון ----------
dur = total; seed = spec.get('music_seed', zlib.crc32(spec['out'].encode())); r0 = np.random.default_rng(seed)
PROGS = {"Am-F-C-G": [[57,60,64],[53,57,60],[48,55,60],[55,59,62]], "C-G-Am-F": [[48,52,55],[55,59,62],[57,60,64],[53,57,60]],
         "Dm-Bb-C-Am": [[50,53,57],[46,50,53],[48,52,55],[45,48,52]], "Em-C-G-D": [[52,55,59],[48,52,55],[55,59,62],[50,54,57]],
         "F-G-Em-Am": [[53,57,60],[55,59,62],[52,55,59],[57,60,64]], "Am-Dm-E-Am": [[45,48,52],[50,53,57],[52,56,59],[45,48,52]]}
STYLES = {"drive": dict(div=2, kick=[0,1,2,3], harm=.5, dec=.09, pad=.05), "chill": dict(div=1, kick=[0,2], harm=.2, dec=.30, pad=.07),
          "pluck": dict(div=4, kick=[0,1,2,3], harm=.3, dec=.06, pad=.04), "bounce": dict(div=2, kick=[0,1.5,2], harm=.6, dec=.12, pad=.05),
          "electro": dict(div=4, kick=[0,1,2,3], harm=.8, dec=.07, pad=.03, saw=True, sub=True, pump=True)}
pname = spec.get('music_prog') or list(PROGS)[r0.integers(len(PROGS))]; sname = spec.get('music_style') or list(STYLES)[r0.integers(len(STYLES))]
bpm = spec.get('music_bpm') or 120; trn = int(spec.get('music_transpose', r0.integers(-4, 5))); ST = STYLES[sname]
chords = [[m + trn for m in c] for c in PROGS[pname]]; order = r0.permutation(3)
sr = 44100; beat = 60 / bpm; n = int(sr * (dur + 0.1)); out = np.zeros(n); drum = np.zeros(n); rng = np.random.default_rng(seed + 7)
def env(L, a=.005, r=.3): x = np.arange(L) / sr; return np.minimum(x / a, 1) * np.exp(-x / r)
def add(sig, st, buf=None):
    buf = out if buf is None else buf; s0 = int(st * sr)
    if s0 >= n: return
    e2 = min(n, s0 + len(sig)); buf[s0:e2] += sig[:e2 - s0]
def saw(fr, x): return sum(np.sin(2*np.pi*fr*h*x) / h for h in range(1, 8)) * .6
f = lambda m: 440 * 2 ** ((m - 69) / 12); bar = 4 * beat
for bi in range(int(np.ceil(dur / bar))):
    ch = chords[bi % 4]; st = bi * bar; L = int(bar * sr); x = np.arange(L) / sr
    add(sum(np.sin(2*np.pi*f(m)*x) + .3*np.sin(4*np.pi*f(m)*x + .3) for m in ch) * np.minimum(x/.4, 1) * np.minimum((bar-x)/.3, 1) * ST["pad"], st)
    for k in range(4):
        L2 = int(beat*.9*sr); x2 = np.arange(L2)/sr
        if ST.get("sub"): add((np.sin(2*np.pi*f(ch[0]-24)*x2) * .9 + np.tanh(3*np.sin(2*np.pi*f(ch[0]-12)*x2)) * .4) * env(L2, .005, .35) * .22, st + k*beat)
        else: add(np.tanh(2*np.sin(2*np.pi*f(ch[0]-12)*x2)) * env(L2, .005, .18) * .16, st + k*beat)
        for h in range(ST["div"]):
            m = ch[order[(k*ST["div"]+h) % 3]] + 12; L3 = int(beat/ST["div"]*sr); x3 = np.arange(L3)/sr
            tone = (saw(f(m), x3) + saw(f(m)*1.006, x3)) * .5 if ST.get("saw") else np.sin(2*np.pi*f(m)*x3) + ST["harm"]*np.sin(4*np.pi*f(m)*x3)
            add(tone * env(L3, .002, ST["dec"]) * .06, st + k*beat + h*beat/ST["div"])
        hat = rng.standard_normal(int(.05*sr)); add(np.diff(np.r_[0, hat]) * env(len(hat), .001, .012) * .08, st + k*beat + beat/2, drum)
        if k in (1, 3): L5 = int(.2*sr); add(rng.standard_normal(L5) * env(L5, .001, .05) * .18, st + k*beat, drum)
    for kb in ST["kick"]:
        L4 = int(.35*sr); x4 = np.arange(L4)/sr; add(np.tanh((2.5 if ST.get("sub") else 1) * np.sin(2*np.pi*(50+90*np.exp(-x4*30))*x4)) * np.exp(-x4*9) * .5, st + kb*beat, drum)
if ST.get("pump"):
    tt = np.arange(n) / sr; out *= 1 - .65 * np.exp(-(tt % beat) / .11)
out += drum; fi, fo = int(.05*sr), int(1.5*sr); out[:fi] *= np.linspace(0, 1, fi); out[-fo:] *= np.linspace(1, 0, fo); out /= np.max(np.abs(out)) * 1.15
stereo = np.stack([out, np.roll(out, int(.012*sr))], 1)
with wave.open(f'{WD}/music.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((stereo*32767).astype('<i2').tobytes())
# קריינות על כרטיסי הסיום: cta_voice (מילת הקוד או כתובת החנות) ו-follow_voice. מוצבת לפי דגימות, כדי שלא תזוז לתחילת הסרטון.
def pcm(path):
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','2','-ar',str(sr),'-f','f32le','-'])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
def rms(x): y = np.abs(x).max(1); y = x[y > 0.02]; return np.sqrt((y ** 2).mean()) if len(y) else 1.0
def supplier_music(path, N):
    """מוזיקת הספק נשמרת. אם היא קצרה מהסרטון: לולאה בנקודה שבה הגל חוזר על עצמו, במעבר רך."""
    m = pcm(path); z = np.nonzero(np.abs(m).max(1) > 0.02)[0]; m = m[z[0]:z[-1] + 1]
    if len(m) >= N: return m[:N]
    x = m.mean(1)[::8]; q = sr // 8; w = 2 * q; e = len(x) - int(.3 * q); ref = x[e - w:e]; best = (-1, 0)
    for L in range(3 * q, e - w - q, 2):
        y = x[e - w - L:e - L]; c = (ref * y).sum() / (np.linalg.norm(ref) * np.linalg.norm(y) + 1e-9)
        if c > best[0]: best = (c, L)
    c, L = best; print(f'MUSIC LOOP match={c:.2f} lag={L/q:.2f}s'); E = e * 8; L *= 8; X = int(.05 * sr); out = m[:E].copy()
    while len(out) < N + X:
        t = m[E - L - X:E]; f = np.linspace(0, 1, X)[:, None]; out[-X:] = out[-X:] * (1 - f) + t[:X] * f; out = np.vstack([out, t[X:]])
    return out[:N]
N = int(total * sr); mix = np.zeros((N, 2)); mus = supplier_music(spec['music_src'], N) if spec.get('music_src') else pcm(f'{WD}/music.wav')[:N]; mix[:len(mus)] = mus * (0.13 / rms(mus))
placed = []
seg_starts = np.cumsum([0] + durs[:-1])
for i, s in enumerate(spec['segments']):  # קריינות לקטע (מונטאז' מתמונות): voice
    if s.get('voice'):
        v = pcm(s['voice']); v = v * (0.16 / rms(v)); s0 = int((seg_starts[i] + 0.12) * sr); e0 = min(N, s0 + len(v))
        g = np.ones(N); r = int(.15 * sr); g[s0:e0] = .3; g[max(0, s0 - r):s0] = np.linspace(1, .3, s0 - max(0, s0 - r)); g[e0:e0 + r] = np.linspace(.3, 1, r)[:max(0, N - e0)]
        placed.append((v, s0, e0, g))
for key, card_start in (('cta_voice', total - durs[-1] - durs[-2]), ('follow_voice', total - durs[-1])):
    if not spec.get(key): continue
    v = pcm(spec[key]); v = v * (0.16 / rms(v)); s0 = int((card_start + 0.2) * sr); e0 = min(N, s0 + len(v))
    assert s0 + len(v) <= int((card_start + durs[-2 if key == 'cta_voice' else -1]) * sr) + sr // 20, f'{key}: הקריינות ארוכה מהכרטיס'
    g = np.ones(N); r = int(.2 * sr); g[s0:e0] = .28; g[max(0, s0 - r):s0] = np.linspace(1, .28, s0 - max(0, s0 - r)); g[e0:e0 + r] = np.linspace(.28, 1, r)[:max(0, N - e0)]
    placed.append((v, s0, e0, g))
for v, s0, e0, g in placed: mix *= g[:, None]
for v, s0, e0, g in placed: mix[s0:e0] += v[:e0 - s0]; print(f'VOICE {s0/sr:.2f}-{e0/sr:.2f}s')
mix = np.tanh(mix * 1.15) * .86; k = int(.5 * sr); mix[-k:] *= np.linspace(1, 0, k)[:, None]
with wave.open(f'{WD}/mix.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype('<i2').tobytes())
run(f'ffmpeg -v error -y -i {WD}/silent.mp4 -i {WD}/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "{spec["out"]}"')
# ---------- דף בדיקה ----------
starts = np.cumsum([0] + durs[:-1])
for i, t in enumerate(starts): run(f'ffmpeg -v error -y -ss {t + min(0.9, durs[i]/2):.2f} -i "{spec["out"]}" -frames:v 1 -vf scale=216:-1 {WD}/c{i}.jpg')
run(f'ffmpeg -v error -y {" ".join(f"-i {WD}/c{i}.jpg" for i in range(len(starts)))} -filter_complex hstack=inputs={len(starts)} {WD}/sheet.jpg')
print('OK', spec['out'], f'{total:.1f}s', os.path.getsize(spec['out']) // 1024, 'KB')
print(f'MUSIC seed={seed} style={sname} prog={pname} bpm={bpm} transpose={trn:+d} | source: original, generated in code')
