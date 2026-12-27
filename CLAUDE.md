# Instructions for an AI agent

The person wants an original 3D hero, a video with skills and a character sheet. Everything is Python for headless Blender, no downloaded models.

## Order of work

1. Ask for the idea if it was not given: who the hero is, one thing nobody else has, what weapon. Do not copy a character from a game, film or book.
2. Read `heroes/mage.py`, `engine/base.py` and the first lines of `engine/shapes.py`. Copy `heroes/mage.py` to `heroes/<name>.py` and change it.
3. Run `powershell -ExecutionPolicy Bypass -File make.ps1 -Hero <name> -Test` and look at `build/<name>/test.jpg`. Name the weakest part and fix it. Repeat at least three times.
4. Show the picture to the person. Go on only when they like it.
5. `-Sheet` makes the character sheet, no switch makes a 6 second video, `-Full` makes four skills and the ultimate. Say how long it will take before you start. Add `-Handle @name` with their name.

## Rules that save time

- Silhouette first. The hero must read at the size of a thumbnail: one big shape on the head, one on the weapon side.
- Two or three main colours and one glowing one.
- Heights: feet 0, belt about 1.0, shoulders 1.4, head centre 1.72. The front looks to -y. The weapon is built on the grip along local z, the hand is at 0.
- Parts inside each other look like cloth sticking through. Check the neck, the hem and the shoulders.
- If the person sends a photo of a hand, a face or an object, follow it and show a close-up before you animate.
- A pose depends only on the frame number. No physics cache and no random values without a seed.
- A new move goes to `engine/moves.py`, a new effect to `engine/fx.py` and to `effects()` in `engine/kit.py`. A move must start and end in the rest pose.
- After a change of the code run the video with `-Fresh`, old frames are kept otherwise.
- If Blender crashes or is slow, add `-OpenGL`.
