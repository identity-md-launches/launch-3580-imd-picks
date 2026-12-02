#!/usr/bin/env python3
"""IMD PICKS - BEYOND THE ODDS: 60 s promo assembly (run from repo root).
Stages: fetch segs audio final vertical. All ffmpeg through `imd-media` with relative paths."""
import json, os, subprocess, sys, shutil
FF = ["imd-media", "ffmpeg", "-hide_banner", "-v", "error", "-y"]
FPS = 30
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", "-an"]
GOLD, BLUE, WHITE = "0xFFC83D", "0x2FD4FF", "white"

def ff(a):
    print("ffmpeg", " ".join(a)[:160], flush=True)
    if subprocess.run(FF + a).returncode: sys.exit("ffmpeg failed")

def dur(p):
    o = subprocess.run(["imd-media", "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    return float(o)

def size(p):
    o = subprocess.run(["imd-media", "ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])

def fetch():
    for rel, url in json.load(open("promo/assets.json")).items():
        out = "work/" + rel
        if not os.path.exists(out) or os.path.getsize(out) < 1000:
            subprocess.run(["curl", "-sSL", "--retry", "3", "-o", out, url], check=True)
    for name, cands in [("b.ttf", ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"]),
                        ("c.ttf", ["/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"])]:
        for c in cands:
            if os.path.exists(c): shutil.copy(c, "work/fonts/" + name); break

def web(name):
    for n in [name, "home_full", "home"]:
        if os.path.exists(f"work/web/{n}.png"): return f"work/web/{n}.png"

def brand():
    for n in ["brand", "logo"]:
        if os.path.exists(f"work/web/{n}.png"): return f"work/web/{n}.png"

# (kind, src, in, dur, slow, flash)
SEGS = [
    ("clip", "c01", 0.0, 7.0, 1.4, False),                       # S1 0-7
    ("clip", "c02", 0.0, 2.0, 1.0, True), ("clip", "c04", 0.0, 1.6, 1.0, True),   # S2 7-20
    ("clip", "c02", 2.2, 2.0, 1.0, True), ("clip", "c05", 1.0, 1.8, 1.0, True),
    ("clip", "c03", 0.3, 2.0, 1.0, True), ("clip", "c09", 0.2, 1.6, 1.0, True),
    ("clip", "c10", 0.0, 2.0, 1.0, True),
    ("clip", "c06", 0.3, 4.4, 1.0, False), ("logo", None, 0, 0.6, 1, True),       # S3 20-25
    ("clip", "c07", 0.0, 2.5, 1.0, True), ("clip", "c02", 3.2, 1.5, 1.0, True),   # S4 25-35
    ("clip", "c07", 2.5, 2.5, 1.0, True), ("clip", "c04", 3.0, 1.5, 1.0, True),
    ("clip", "c03", 2.5, 2.0, 1.25, True),
    ("zoom", "home", 0, 2.0, 1, True), ("zoom", "connect", 0, 1.8, 1, False),    # S5 35-47
    ("zoom", "sports", 0, 1.6, 1, False), ("clip", "c03", 3.5, 0.8, 1.0, True),
    ("zoom", "report", 0, 2.0, 1, True), ("clip", "c05", 3.6, 0.8, 1.0, True),
    ("scroll", "report_full", 0, 3.0, 1, False),
    ("clip", "c08", 0.0, 4.0, 1.0, True), ("clip", "c10", 2.6, 1.5, 1.0, True),   # S6 47-54
    ("clip", "c05", 3.4, 1.5, 1.0, True),
    ("end", "c07", 0, 6.0, 1, True),                              # S7 54-60
]
assert abs(sum(s[3] for s in SEGS) - 60.0) < 1e-6, sum(s[3] for s in SEGS)

def segs():
    lst = []
    for i, (k, src, ss, d, slow, flash) in enumerate(SEGS):
        out = f"work/seg/s{i:02d}.mp4"; n = round(d * FPS)
        fl = ",fade=t=in:st=0:d=0.12:color=white" if flash else ""
        if k == "clip":
            p = f"work/clips/{src}.mp4"; L = dur(p)
            if d / slow > L - 0.05: slow = d / (L - 0.05)
            ss = max(0.0, min(ss, L - d / slow - 0.05))
            vf = f"setpts={slow}*PTS,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps={FPS},eq=contrast=1.07:saturation=1.15{fl}"
            ff(["-ss", f"{ss:.3f}", "-i", p, "-vf", vf, "-frames:v", str(n)] + ENC + [out])
        elif k == "zoom":
            vf = (f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
                  f"zoompan=z='1+0.12*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={FPS}{fl}")
            ff(["-loop", "1", "-framerate", str(FPS), "-i", web(src), "-vf", vf, "-frames:v", str(n)] + ENC + [out])
        elif k == "scroll":
            p = web(src); w, h = size(p); h2 = int(h * 1920 / w)
            S = max(0, min(h2 - 1080, 2600))
            vf = f"scale=1920:-2,pad=1920:'max(ih,1080)',crop=1920:1080:0:'{S}*t/{d}',fps={FPS}{fl}"
            ff(["-loop", "1", "-framerate", str(FPS), "-i", p, "-vf", vf, "-frames:v", str(n)] + ENC + [out])
        elif k == "logo":
            b = brand(); ins = ["-f", "lavfi", "-i", f"color=c=0x05070f:s=1920x1080:r={FPS}:d={d}"]
            if b:
                ins += ["-loop", "1", "-i", b]
                fc = f"[1:v]scale=w=1300:h=420:force_original_aspect_ratio=decrease[l];[0:v][l]overlay=(W-w)/2:(H-h)/2:shortest=1{fl}"
            else: fc = "[0:v]null" + fl
            ff(ins + ["-filter_complex", fc, "-frames:v", str(n)] + ENC + [out])
        elif k == "end":
            b = brand(); ins = ["-i", f"work/clips/{src}.mp4"]
            fc = f"[0:v]setpts=1.25*PTS,scale=1920:1080,fps={FPS},boxblur=6:1,eq=brightness=-0.2:saturation=1.35,tpad=stop_mode=clone:stop_duration=3"
            if b:
                ins += ["-loop", "1", "-i", b]
                fc += f"[bg];[1:v]scale=w=900:h=230:force_original_aspect_ratio=decrease,format=rgba,fade=t=in:st=0.1:d=0.5:alpha=1[l];[bg][l]overlay=(W-w)/2:55"
            fc += fl
            ff(ins + ["-filter_complex", fc, "-frames:v", str(n)] + ENC + [out])
        lst.append(f"file 's{i:02d}.mp4'")
    open("work/seg/list.txt", "w").write("\n".join(lst) + "\n")
    ff(["-f", "concat", "-i", "work/seg/list.txt", "-c", "copy", "work/master.mp4"])

NARR = [  # start, chunks (subtitles)
    (3.0, ["Got your attention?", "Good."]),
    (7.8, ["In sports, anything can happen.", "Every second. Every move.", "Every possibility."]),
    (20.6, ["Still guessing? Come on."]),
    (25.4, ["IMD PICKS is your AI-powered", "sports prediction platform.", "An entire Swarm of intelligent agents", "researching statistics, injuries,", "performances and matchups,", "so you don't have to."]),
    (35.4, ["Connect your wallet.", "Spend just one IMD.", "Let the Swarm analyze up to fourteen games", "and deliver one powerful,", "easy-to-understand report."]),
    (47.2, ["The Swarm works together to give you", "the best predictions possible.", "But even the best intelligence", "can't guarantee the outcome."]),
    (54.4, ["Don't just follow the odds.", "Go beyond them.", "IMD PICKS."]),
]

def timing():
    res = []
    for i, (st, chunks) in enumerate(NARR):
        end_lim = (NARR[i + 1][0] - 0.15) if i + 1 < len(NARR) else 59.7
        D = dur(f"work/aud/n{i+1}.mp3"); tempo = max(1.0, D / (end_lim - st)); D2 = D / tempo
        res.append((st, tempo, D2, chunks))
    return res

EXPR = ("st(1,mod(t,0.46875));"
        "st(2,if(lt(mod(t,30),7.5),110,if(lt(mod(t,30),15),87.31,if(lt(mod(t,30),22.5),130.81,98))));"
        "st(3,sin(2*PI*(48*ld(1)+3.6*(1-exp(-28*ld(1)))))*exp(-7*ld(1)));"
        "st(4,(sin(2*PI*ld(2)*t)+0.5*sin(4*PI*ld(2)*t)+0.33*sin(6*PI*ld(2)*t)+0.6*sin(2*PI*ld(2)*1.189*t)+0.6*sin(2*PI*ld(2)*1.498*t))*0.09);"
        "st(5,sin(PI*ld(2)*t)*(1-exp(-12*ld(1)))*0.35);"
        "st(6,(random(9)*2-1)*exp(-45*mod(t+0.234375,0.46875))*0.18);"
        "st(7,mod(t,1.875));"
        "st(8,(sin(4*PI*ld(2)*t)+0.5*sin(8*PI*ld(2)*t)+0.3*sin(12*PI*ld(2)*t))*exp(-3.5*ld(7))*0.22);"
        "st(10,gte(t,7)*lt(t,59.2));"
        "st(11,sin(2*PI*(28*(t-7)+28*(1-exp(-6*(t-7)))))*exp(-1.6*(t-7))*gte(t,7)*0.9);"
        "st(12,sin(2*PI*(28*(t-54)+28*(1-exp(-6*(t-54)))))*exp(-1.4*(t-54))*gte(t,54)*0.9);"
        "st(13,(random(9)*2-1)*pow(max(0,(t-3.5)/3.5),2)*lt(t,7)*0.25);"
        "st(14,between(t,22.5,22.95)*((random(9)*2-1)*0.3+sin(2*PI*(400*t+90*sin(2*PI*11*t)))*0.3)*pow(sin(2*PI*9*t),2));"
        "st(15,if(between(t,22.6,24.5),0.12,1));"
        "ld(15)*(ld(10)*(ld(3)*0.55+ld(5)+ld(6)+ld(8))+ld(4)*(0.6+0.4*ld(10))+lt(t,7)*gte(t,1)*ld(3)*0.35)+ld(11)+ld(12)+ld(13)+ld(14)")

def audio():
    T = timing(); ins = []; g = [f"aevalsrc=exprs='{EXPR}':s=48000:d=60,volume=0.16,aecho=0.8:0.6:45|90:0.25|0.15,lowpass=f=13000,pan=stereo|c0=c0|c1=c0[mus]"]
    for i, (st, tempo, D2, _) in enumerate(T):
        ins += ["-i", f"work/aud/n{i+1}.mp3"]; ms = int(st * 1000)
        g.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={tempo:.4f},adelay={ms}|{ms},apad=whole_dur=60[n{i}]")
    g.append("".join(f"[n{i}]" for i in range(len(T))) + f"amix=inputs={len(T)}:normalize=0,volume=1.3,asplit=2[nar][sc]")
    g.append("[mus][sc]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[duck]")
    g.append("[duck][nar]amix=inputs=2:normalize=0,alimiter=limit=0.95,afade=t=out:st=59.0:d=1.0,atrim=0:60[out]")
    open("work/audio_graph.txt", "w").write(";\n".join(g))
    ff(ins + ["-filter_complex_script", "work/audio_graph.txt", "-map", "[out]", "-c:a", "pcm_s16le", "work/mix.wav"])

TXT = [0]
def dt(text, t0, t1, size, color, y, font="c", box=False):
    path = f"work/txt/{TXT[0]:03d}.txt"; TXT[0] += 1
    open(path, "w").write(text)
    a = f"if(lt(t,{t0}+0.2),(t-{t0})/0.2,1)"
    s = (f"drawtext=fontfile=work/fonts/{font}.ttf:textfile={path}:expansion=none:fontsize={size}:fontcolor={color}"
         f":x=(w-text_w)/2:y={y}:enable='between(t,{t0},{t1})':alpha='{a}':borderw={max(2, size // 20)}:bordercolor=black@0.75")
    if box: s += f":box=1:boxcolor=black@0.5:boxborderw={max(8, size // 4)}"
    return s

def overlays(v):
    """v=False: 3840x2160 ; v=True: 1080x1920 (video band at y 656..1264)."""
    k = 0.38; out = []
    def add(text, t0, t1, s16, color, y16, yv, sv=None, font="c", box=False):
        out.append(dt(text, t0, t1, (sv or int(s16 * k)) if v else s16, color, yv if v else y16, font, box))
    has_brand = brand() is not None
    add("REAL INTELLIGENCE.", 27.0, 35.0, 150, WHITE, 560, 330)
    add("REAL RESEARCH.", 28.2, 35.0, 150, WHITE, 740, 400)
    add("BEYOND THE ODDS.", 29.4, 35.0, 180, GOLD, 940, 480)
    add("FROM 1 IMD.", 36.2, 47.0, 120, GOLD, 70, 300, box=True)
    add("UP TO 14 GAMES.", 38.2, 47.0, 120, WHITE, 250, 380, box=True)
    add("ONE POWERFUL REPORT.", 40.2, 47.0, 120, BLUE, 430, 460, box=True)
    add("Real imdpicks.com screen captures  ·  1 IMD for 1–4 events, 1.5 IMD for 5–9, 2 IMD for 10–14, plus gas", 35.2, 47.0, 50, WHITE, 1830, 1290, sv=20, font="b", box=True)
    if not has_brand: add("IMD PICKS", 24.4, 25.0, 320, GOLD, 900, 860)
    if not has_brand: add("IMD PICKS", 54.2, 60.0, 260, GOLD, 200, 700)
    add("BEYOND THE ODDS.", 54.6, 60.0, 190, WHITE, 620, 1300)
    add("REAL INTELLIGENCE. REAL RESEARCH.", 55.0, 60.0, 105, BLUE, 870, 1380)
    add("POWERED BY THE IMD SWARM", 55.3, 60.0, 85, GOLD, 1020, 1440)
    add("IMDPICKS.COM", 55.0, 60.0, 250, WHITE, 1180, 330, sv=110)
    add("Predictions are not guarantees. Bet responsibly. 18+ or legal gambling age.", 55.6, 60.0, 64, WHITE, 1520, 1560, sv=28, font="b", box=True)
    for st, tempo, D2, chunks in timing():
        tot = sum(len(c) + 6 for c in chunks); t = st
        for c in chunks:
            d = D2 * (len(c) + 6) / tot
            out.append(dt(c, round(t, 2), round(t + d, 2), 40 if v else 92, WHITE, 1700 if v else "h-text_h-110", font="b", box=True))
            t += d
    return out

def final():
    vf = ["scale=3840:2160:flags=lanczos"] + overlays(False)
    open("work/final_16x9.txt", "w").write("[0:v]" + ",\n".join(vf) + "[v]")
    ff(["-i", "work/master.mp4", "-i", "work/mix.wav", "-filter_complex_script", "work/final_16x9.txt", "-map", "[v]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-b:v", "6500k", "-maxrate", "9000k", "-bufsize", "14000k", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", "60", "artifacts/video.mp4"])

def vertical():
    g = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:2,eq=brightness=-0.25[bg];"
         "[b]scale=1080:608[fg];[bg][fg]overlay=0:656," + ",\n".join(overlays(True)) + "[v]")
    open("work/final_9x16.txt", "w").write(g)
    ff(["-i", "work/master.mp4", "-i", "work/mix.wav", "-filter_complex_script", "work/final_9x16.txt", "-map", "[v]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-b:v", "5000k", "-maxrate", "7000k", "-bufsize", "10000k", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", "60", "artifacts/video_9x16.mp4"])

def audio_simple():
    T = timing(); ins = []; g = []
    for i, (st, tempo, D2, _) in enumerate(T):
        ins += ["-i", f"work/aud/n{i+1}.mp3"]; ms = int(st * 1000)
        g.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={tempo:.4f},adelay={ms}|{ms},apad=whole_dur=60[n{i}]")
    g.append("".join(f"[n{i}]" for i in range(len(T))) + f"amix=inputs={len(T)}:normalize=0,atrim=0:60[out]")
    open("work/audio_graph2.txt", "w").write(";\n".join(g))
    ff(ins + ["-filter_complex_script", "work/audio_graph2.txt", "-map", "[out]", "-c:a", "pcm_s16le", "work/mix.wav"])

def final_simple():
    ff(["-i", "work/master.mp4", "-i", "work/mix.wav", "-vf", "scale=3840:2160:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast",
        "-b:v", "6500k", "-maxrate", "9000k", "-bufsize", "14000k", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-t", "60", "artifacts/video.mp4"])

if __name__ == "__main__":
    for s in (sys.argv[1:] or ["fetch", "segs", "audio", "final", "vertical"]): globals()[s]()
