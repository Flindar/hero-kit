# hero-kit

Make your own 3D hero with an AI agent: the model, four skills and an ultimate, a video with sound and a character sheet. Everything is code for Blender. No downloaded models, no gaming GPU.

![Viking, video with four skills and the ultimate](docs/viking.gif)

![Character sheet](docs/sheet.jpg)

## You need

- Windows with Chrome or Edge
- [Blender](https://www.blender.org/download/), tested with 5.3.1
- [ffmpeg](https://ffmpeg.org/download.html) in your PATH
- an AI agent that can run programs on your computer, if you do not want to write the hero yourself. I use Claude

## Make your own hero

Download this repo, open the folder in your agent and write:

> Read CLAUDE.md. Make me a new hero: [your idea]. Show me the test picture before you render the video.

The agent copies one of the heroes, builds the new body from simple shapes, looks at test frames and fixes them. The moves, effects, sound, panel and sheet already work for every new hero, so only the body has to be made.

## Run it yourself

```powershell
powershell -ExecutionPolicy Bypass -File make.ps1 -Hero viking -Test
```

| Switch | Result | Time on my laptop |
| --- | --- | --- |
| `-Test` | 16 frames of all moves in one picture | about 1 minute |
| `-Sheet` | character sheet, 3200 x 1800 | about 1 minute |
| no switch | 6 second video, one skill and a turn | about 10 minutes |
| `-Full` | 17 second video, four skills, a turn and the ultimate | about 26 minutes |

The laptop has a Ryzen 5 7430U and integrated graphics. Results are in `build/<hero>`. A stopped render goes on where it stopped. After changing the code add `-Fresh`. If Blender crashes or is slow, add `-OpenGL`. Your name for the panel: `-Handle @name`.

## Heroes

![Viking, plague doctor and frost mage](docs/heroes.jpg)

`viking`, `doctor` and `mage`. `heroes/mage.py` is the shortest one, start from it. A hero file holds the name, the colour, the texts, a list of skills and `build()` with the shapes.

One skill is one line:

```python
('Ice Slam', 'The axe hits the ground and ice breaks out.', 'slam', 'crystals', 'strike'),
```

- moves: `slam`, `sweep`, `raise`, `spin`, `ultimate`
- effects: `crystals`, `ring`, `sparks`, `bolt`, `ultimate`
- sounds: `strike`, `bash`, `storm`, `fire`, `flask`, `slash`, `cuts`, `leap`

## Files

- `heroes/`: one file per hero
- `engine/moves.py`: the moves as lists of frames and angles
- `engine/shapes.py`, `hand.py`, `fx.py`: shapes, the hand and the effects
- `engine/kit.py`: timeline, light, camera and the pictures for the sheet
- `engine/panel/`, `sheet.html`, `sound.ps1`, `render.ps1`: panel, sheet, sound and video

More prompts are in [PROMPTS.md](PROMPTS.md).

New heroes, moves and effects are added here over time. This is a simplified version of the code behind the videos on [@8Flindar8](https://x.com/8Flindar8), written with Claude. The full characters from the videos are not included.

MIT license.
