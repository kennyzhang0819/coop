# Sound

Everything one hears is made by script: no recordings, no downloads, nothing of other games. **Nobody who made it could hear it**: it was judged by spectrum, loudness and length, so a pair of ears should go over it first of all (the list at the end).

| | |
| --- | --- |
| `tools/sound/synth.py` | what sounds are made of: thumps, struck wood, metal, glass and bells, throats, bubbles, crackle, rooms; and how the ear weighs them |
| `tools/sound/cues.py` | a function a sound, how many versions of it, how loud |
| `tools/sound/build.py` | makes `art/sound/*.qoa`, ten seconds: `python3 tools/sound/build.py [word] [--look <dir>]`. It fails if one is shrill, off its loudness, or lost on small loudspeakers |
| `tools/sound/music.py` | makes the three layers of music, `art/sound/music_*.ogg` (needs ffmpeg) |
| `view/sound/cues.gd` | which sound for which event, and the limits: how many at once, how far apart, how much it matters |
| `view/sound/sound.gd` | plays them: one node under `play3d.gd`, `heard()` after each tick |
| `view/sound/music.gd` | opens and shuts the layers by danger |
| `tests/sound_check.gd` | that all of it holds |

Never edit `art/sound/`. Python with numpy; Godot itself packs the files (`pack.gd`).

## How it is kept bearable

- **A swarm is one sound.** Three beds (feet and mutter, a crowd, the ground itself) hand over to one another, 3.4 dB more whenever the swarm doubles. Single blows, bows and deaths lie over it, each kind with a limit and a least distance in time; the same again within a third of a second is quieter.
- **The hero comes first.** What matters 7 or more in `LIMITS` goes to the bus Front; while it sounds, the crowd steps back. Music steps back for everything.
- **Loudness by place**: full within 10 cells of the middle of the picture, 0.85 dB less for each further cell, dull from 19 on, nothing beyond 34; quieter when the camera is high. Left and right as in the picture.
- **Never the same twice**: five to eleven versions of what is frequent, longer or shorter, higher or lower, and turned a little each time it is played.
- **A skill draws breath and falls heavy**: a soft wind-up at `skill`, the blow at `blow`. Ordinary skills are kept 6 dB below the great ones (R), or every fourth second would jump.
- **Nothing shrill**: at most 30% of what the ear gets may lie between 2.5 and 7 kHz; most have under 10.
- In peace the music plays a minute and a half and is silent for nearly one.

Buses: Master > Effects > Front, Crowd (Near, Far, Beds), Page; Master > Music. The three sliders are in Settings, Sound.

## Measured

`godot --headless --path . -s tools/sound/mix.gd -- out.wav` records a fight as it leaves for the loudspeaker, in real time; `tools/sound/heroes.gd -- out.wav me=regard` a hero in his yard or, with `mission=stand at=300`, in Last Stand from that second on (both missions come with claude/missions). `python3 tools/sound/hear.py out.wav` says how it is and draws it.

| | LUFS |
| --- | --- |
| quiet | -29 |
| 30 enemies | -25 |
| 250 enemies | -20 |
| a skill over them | -24 to -15 |
| the three great ones (R) | around -14 |
| minutes of Last Stand with a hero in the middle of it | -20 to -16 |
| a gate that bursts, a boss, won | -16 to -14 |

Nothing reaches the ceiling. In Last Stand (claude/missions at 24c7f2ca) two to four times in fifty seconds one second is more than 8 LU louder than the one before, mostly when a fight begins out of quiet.

## A new sound

Write a function in `cues.py`, add it to `CUES`, run `build.py <name>`, name it in `view/sound/cues.gd`. An event that always sounds the same goes to `PLAIN`, a word of a mission to `SAYS`, a hero to `HEROES`, `SKILLS`, `BLOWS`, `STEPS`. Whatever has no file is silent and breaks nothing. From anywhere in the view: `Sound.page("ui_buy")`.

## For ears

`godot --path . res://scenes/sounds.tscn` plays all of them, each by its name in large letters, in about six minutes: Space waits, arrows go back and on, **B says that one is bad**. The list of the bad ones is in the clipboard at once, and in `user://sounds_bad.txt`. `-- from=gate_burst` begins there, `-- only=h_` plays only the Hunger's.

- Are the Hunger's blows heavy or only loud? Does Swallow make one shudder or laugh?
- Does a battle of ten minutes tire? What first? (`LIMITS` in `cues.gd`: dB, or fewer at once.)
- Are skills felt without hurting? `OFTEN` and `GREAT` in `sound.gd`.
- Is the swarm's bed a swarm, or wind?
