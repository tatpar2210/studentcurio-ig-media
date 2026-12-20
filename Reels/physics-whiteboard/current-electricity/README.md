# Current Electricity (Class 12 Physics, Ch 3): topic videos

One whiteboard video per card of the Current Electricity mind map. 1080×1920, 30 fps, Hinglish voiceover (ElevenLabs `eleven_v4`, voice "Srishti J", sped up 1.1×, −14 LUFS). Symbols on screen follow NCERT; ε is spoken as "E".

| # | Topic | Planned URL slug | Video |
|---|-------|------------------|-------|
| 01 | Current & drift velocity | `drift-velocity` | 44 s |
| 02 | Mobility, Ohm's law & resistivity | `ohms-law-resistivity` | 37 s |
| 03 | V–I characteristics | `vi-characteristics` | 33 s |
| 04 | Resistivity & temperature | `resistivity-temperature` | 40 s |
| 05 | Combinations & electrical power | `combinations-electrical-power` | 36 s |
| 06 | EMF & internal resistance | `emf-internal-resistance` | 38 s |
| 07 | Kirchhoff's rules | `kirchhoffs-rules` | 37 s |
| 08 | Wheatstone bridge | `wheatstone-bridge` | 36 s |
| 09 | Problem toolkit & traps | `problem-toolkit` | 34 s |

Planned page: `/learn/cbse/class-12/physics/mind-maps/current-electricity/<slug>`.

## Rebuild
- `src/scripts.json`: narration per topic. `src/voiceover/NN.json`: word timings returned by ElevenLabs (original speed); every animation event is anchored to these words.
- `python3 src/scenes.py <1-9> stills <seconds…>` writes check frames; `python3 src/scenes.py <1-9> video out.mp4` renders the silent video (needs `vo/NN.json` next to it, cairocffi, Caveat + Kalam fonts).
- Mux: `ffmpeg -i v.mp4 -i a.m4a -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4`
