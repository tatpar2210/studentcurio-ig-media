# Class 12 Physics whiteboard explainers

Short hand-drawn whiteboard videos, one concept each, 9:16 (1080×1920, 30 fps), Hinglish voiceover.

| # | Concept | Chapter | Length |
|---|---------|---------|--------|
| 01 | Charging a capacitor | Ch 2 Electrostatic Potential and Capacitance | 47 s |

## How a video is made
1. Script in Hinglish (English terms, numbers spoken in English): `src/NN-...-script.txt`.
2. Voiceover: ElevenLabs, model `eleven_v4`, voice "Srishti J – Fun & Friendly Teacher" (`vP4YcPOd8aNphx4gydLK`), sped up 1.2× and loudness-normalised to −14 LUFS:
   `ffmpeg -i vo.mp3 -af "atempo=1.2,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k vo_fast.m4a`
3. Animation: `src/render.py` (Python + cairocffi). Fonts: Caveat and Kalam (Google Fonts), with Comic Relief / DejaVu Sans as fallbacks for τ and Ω. Event times in the script are the voiceover's word timings (original speed); `SPEED` maps them to video time.
   - `python3 render.py stills 20.8 41.5` writes check frames
   - `python3 render.py video out.mp4` renders the silent video
4. Mux: `ffmpeg -i out.mp4 -i vo_fast.m4a -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4`

Content stays above y ≈ 1600 so the Instagram caption doesn't cover it.
