# IMD PICKS — BEYOND THE ODDS (60 s promo)

Delivered output: `artifacts/video.mp4` (uploaded separately, not committed). A 9:16 version is also built locally at
`artifacts/video_9x16.mp4`; only `artifacts/video.mp4` is uploaded as the named output.

## Specs of `artifacts/video.mp4`
- Container MP4 with `+faststart`. Video is H.264 (libx264), yuv420p, **3840x2160 (4K, 16:9)**, 30 fps, about 6.5 Mb/s.
- Audio is AAC-LC, 48 kHz stereo, 192 kb/s.
- Duration **60.0 s**. Measured ffprobe output is listed at the end of this file.
- Vertical version: H.264/AAC, 1080x1920, 60 s. The 16:9 master sits in the middle over a blurred fill, and the text is laid out for vertical.

## How it was made (`promo/`)
- `capture.cjs` and `capture2.cjs` use headless Chromium (Playwright) on **https://imdpicks.com**. They take real screenshots of the
  homepage, the wallet **Connect** dialog, the Sports page, a hi-res capture of the site's own logo/brand link, and a **real delivered public
  report** (`#/r/0xc2f1…342f/26523980`, "Analysis of 4 events", an NHL report). Scene 5 uses only these pixel captures, animated with
  zoom and scroll moves. Nothing on the site was redesigned or imitated.
- Sports/AI footage: 10 five-second 1080p clips generated with Replicate `bytedance/seedance-1-pro-fast`. The prompts are in the
  build history and are described per scene in `promo/build.py`'s `SEGS`. The clips cover the volleyball dive, MMA exchange, takedown,
  finishing combination, hockey, soccer bicycle kick, football and tennis, volleyball spike plus hockey goal, the coin-flip fan, and the AI swarm.
- Narration: Replicate `minimax/speech-02-hd`, an English deep male voice, using the brief's exact lines. Each line is placed at its scene
  time and time-stretched only if it would overrun its slot.
- Music: original, synthesised procedurally in ffmpeg (`aevalsrc` expression in `build.py`). It has a 128 BPM kick, a sub-bass,
  minor-key pads and brass-like stabs, a hi-hat, a riser into a bass drop at 7 s, a record scratch and comic pause at about 22.6 s, and a
  second impact on the logo at 54 s. The music ducks under the narration through a sidechain compressor.
- Subtitles and on-screen text are burned in with ffmpeg `drawtext` (DejaVu Sans Bold / Condensed Bold).
- Rebuild: `python3 -I promo/build.py` (stages `fetch segs audio final vertical`). Asset URLs are in `promo/assets.json`; Replicate
  delivery URLs expire, so a rebuild after expiry needs regenerated clips.

## Limitations / honest notes
- **Wallet connection and a paid run were not performed.** No wallet or IMD was available. The footage shows the site's real
  Connect dialog and an existing public delivered report, not a report bought for this video.
- The Sports page showed "Schedule unavailable" (ESPN schedules not loading) at capture time, so that is what the authentic capture shows.
- The site's price is **1 IMD for 1–4 events, 1.5 IMD for 5–9, 2 IMD for 10–14, plus gas**. The brief's narration line "Spend just one
  IMD… up to fourteen games" was kept as written. The on-screen text therefore reads **"FROM 1 IMD."** instead of "1 IMD.", and a fine-print line
  with the real price tiers is shown during the website scene. Please confirm or re-record the line.
- Supported markets on the site are UFC, NHL, NFL, NBA, MLB, tennis and football (soccer). Beach volleyball appears only as action imagery
  and is never presented as a prediction market.
- All sports footage is AI-generated: the generator's realism is the limit, and fight choreography is not real-fighter quality. The 4K is
  upscaled (lanczos) from 1080p clips and captures, with text rendered natively at 4K.
- The 5 s clips are reused across scenes to fill 60 s. Subtitle chunk timings are spread across each narration line in proportion to
  text length, not word-aligned.
- No predictions, accuracy figures or winnings are claimed. The end card shows the disclaimer
  "Predictions are not guarantees. Bet responsibly. 18+ or legal gambling age." and IMDPICKS.COM stays on screen until 60 s.
- Structural checks (codec, duration, size) were run. Visual quality was spot-checked on a contact sheet only.

## Measured (ffprobe)
```
== artifacts/video.mp4
codec_name=h264
width=3840
height=2160
pix_fmt=yuv420p
codec_name=aac
sample_rate=48000
channels=2
duration=60.000000
size=45462525
bit_rate=6061670
== artifacts/video_9x16.mp4
codec_name=h264
width=1080
height=1920
pix_fmt=yuv420p
codec_name=aac
sample_rate=48000
channels=2
duration=60.000000
size=35006053
bit_rate=4667473
```
