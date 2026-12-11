**Download v0.7.13:** https://github.com/ImBoolean-2/loomis-head-guide/releases/tag/v0.7.13

Hi everyone,

A new version of **Loomis Head Guide** is out. It is a free, offline plugin for Krita that
draws a 3D head you can rotate, pose and adjust while you draw, so you always have the
construction in front of you. No accounts, no network.

This release fixes the things that got in the way while drawing.

![Rotating a Loomis head in the docker](https://raw.githubusercontent.com/ImBoolean-2/loomis-head-guide/main/docs/media/0.7.13/rotate.gif)

## What's new

- **The head no longer breaks when you rotate it.** Before, turning or moving a head could
  leave half of it on the canvas, or make it disappear, until you closed and reopened the
  file. Now it stays whole while you work.
- **Your position sticks.** Move the head where you need it with Krita's Move tool and it
  stays there — rotating, changing head type or reopening the file no longer sends it back.
- **The Asaro head uses the real bust.** It is no longer a mesh drawn by hand: it is a
  simplified copy of the real Asaro head, with cleaner planes around the brow, cheekbone,
  jaw and neck. Still a study, not a final sculpt (more below).
- **It works with Grimoire of Color, or without it.** If you use Grimoire, you can save the
  head into your character and it stays there. If you don't, the plugin works on its own.
- **The Features tab fits again.** At the docker's normal width, the last checkboxes and
  sliders were cut off on the right. Now every control is visible.
- **Quick Access Manager works again.** If you use it, its quick actions — clipping masks,
  grouping layers — stopped working while this plugin was installed. That was our fault,
  and it is fixed.
- **Smaller comforts:** the canvas waits half a second before redrawing while you drag a
  slider (so undo stays usable), each head gets its own layer, and the panel speaks English,
  Spanish, Portuguese and French.

## The panels

![Touring the docker tabs](https://raw.githubusercontent.com/ImBoolean-2/loomis-head-guide/main/docs/media/0.7.13/panels-tour.gif)

| | |
|---|---|
| ![Move tab](https://raw.githubusercontent.com/ImBoolean-2/loomis-head-guide/main/docs/media/0.7.13/panel-move.png) | ![Guides tab](https://raw.githubusercontent.com/ImBoolean-2/loomis-head-guide/main/docs/media/0.7.13/panel-guides.png) |
| ![Features tab](https://raw.githubusercontent.com/ImBoolean-2/loomis-head-guide/main/docs/media/0.7.13/panel-features.png) | ![Hair tab](https://raw.githubusercontent.com/ImBoolean-2/loomis-head-guide/main/docs/media/0.7.13/panel-hair.png) |

![Changing cranium and jaw proportions](https://raw.githubusercontent.com/ImBoolean-2/loomis-head-guide/main/docs/media/0.7.13/proportions.gif)

## A note on the Asaro head

The Asaro head is still **a work in progress**. It is there to help you block in planes,
not to measure proportions from: seen from the side, the profile, the skull and the ear are
still simple, and its panel has only a few options (planes, edges, shading, detail). Use
Loomis for the careful construction and Asaro for the plane study. The mesh is a modified
version of the Asaro head scan by **ivan4akir** (CC BY 4.0), designed by **John Asaro**.

## Install

1. Download the ZIP from the release: https://github.com/ImBoolean-2/loomis-head-guide/releases/tag/v0.7.13
2. In Krita: **Tools → Scripts → Import Python Plugins**, and choose the ZIP.
3. Restart Krita and enable it in **Settings → Configure Krita → Python Plugin Manager**.
4. Open **Settings → Dockers → Loomis Head Guide**.

Made for Krita 5.3 (I use 5.3.4.1). Krita 6 should work through the compatibility layer, but
I could not test it yet.

## Links

- Download and notes: https://github.com/ImBoolean-2/loomis-head-guide/releases/tag/v0.7.13
- Repository: https://github.com/ImBoolean-2/loomis-head-guide
- Heads and contribution guide: https://github.com/ImBoolean-2/loomis-head-guide/tree/main/heads
- Issues and requests: https://github.com/ImBoolean-2/loomis-head-guide/issues

## Credits

Original Loomis Head Generator by lm0ss (GPL-3.0). Loomis Method Head Guide by Nedeljko
Umjetnik. This fork and its improvements by imboolean. Free, GPL-3.0, no accounts, no
network, no telemetry.

If you try it, tell me what you would like next — more head types, more hair patterns, or
something else. And if a head still breaks when you rotate it, open an issue and tell me
what you did; that is exactly the kind of thing I want to hear about.
