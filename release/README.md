# Release

`loomis-head-guide-0.7.15.zip` is the installable package and the build that follows the
last public release, **0.7.13**. Its root contains `loomis_head/` and
`loomis_head.desktop`, so Krita's **Tools → Scripts → Import Python Plugins** accepts it
directly. The ZIP has no user state and no caches: the plugin keeps its data in
`<app data>/loomis_head/`, a sibling of `pykrita/loomis_head/`, and never writes it from
the package.

The ZIP is built from the `loomis_head/` folder in this repository:

```bash
cd ..
zip -r -X release/loomis-head-guide-0.7.15.zip loomis_head loomis_head.desktop \
  -x '*/__pycache__/*' '*.pyc' '*.bak*'
```

0.7.3 to 0.7.14 stayed local, so there is no ZIP or patch for them.

## What changed since 0.7.13

- **Compact docker (0.7.14, PR #1 by gusdeyw)**: six tabs with **Library** last, preview
  140–240 px, real layout floor **361 × 373 px**, the tab strip scrolls at 361 px, and
  Library stays reachable. **Aplicar al lienzo** moves to the fixed block and is always
  visible; the three resets sit in a 2×2 grid. The Features *Show* row clips at 361 px and
  fits at 520 px.
- **Cranium performance (F2)**: `_circle_on_plane` fuses the `Vector3` arithmetic with the
  same IEEE order. 480/480 Loomis and 32/32 Asaro SVGs are byte-identical; p95 Flatpak
  14.85 → 9.44 ms (features+hair 512, −36.5%) and 8.72 → 5.82 ms (base 512, −33.3%).
  `loomis_head/bench_build_svg.py` reproduces the table.
- **Quaternion clamp (0.7.15)**: `w` is saturated to `[-1, 1]` before `acos`/`sqrt`, so the
  rotation slider near ±180 no longer raises `ValueError: math domain error`.
- **`N∘D∘B` redraw (0.7.15)**: the node transform captured before deleting the shapes is
  composed into the redraw, so Move/Transform from the Move tab no longer returns the head
  to its previous position or pushes it outside the canvas.
- **Compatibility**: no new persisted keys and no schema change. A 0.7.13 installation
  keeps its presets, heads, language, Delay and manual positions after importing 0.7.15.

## Migration check

`loomis_head/test_migration_compat.py` mirrors the Flatpak layout in a temporary
`XDG_DATA_HOME` (state in `loomis_head/`, code in `pykrita/loomis_head/`), seeds a 0.7.13
`guides.json`/`settings.json`/`presets.json`, builds the 0.7.15 docker and checks:

- settings, presets and characters load unchanged and the language is applied;
- guides restore with their models, normalized position, `transform`/`transformIsDelta`,
  `models` and `center`;
- `layerTransform` from a 0.7.13 preset is still read as a delta;
- no new persisted key appears in settings, presets or guides;
- simulating the ZIP install writes only into `pykrita/` and leaves the state bytes alone.

## Other files

- `loomis-head-guide-0.7.15.patch` — cumulative diff from the 0.5.0 base (`b8a762d`),
  excluding `release/` and `docs/media/`. See `UPSTREAM-DIFF-0.7.15.md`.
- `UPSTREAM-DIFF-0.7.15.md` — per-area summary of the diff, how to apply it and its base.
- `RELEASE-NOTES-0.7.15.md` — user-facing release notes, **in Spanish**, including
  *Actualizar desde 0.7.13*.
- `README-UPSTREAM.md` — handoff for the upstream author.
- `PR-1-COMMENT.md` — draft comment for PR #1 (not published here).
- Older builds (`0.7.13`, `0.7.2`, `0.7.1`, `0.7.0`, `0.6.x`, `0.5.x`, their
  `UPSTREAM-DIFF-*.md`) — kept as history.

## Checks before publishing

```bash
cd loomis_head && python3 -m unittest test_generator test_asaro   # 160 tests in 0.7.15

# docker tests: SKIP on a host without PyQt5, real offscreen run in Krita's flatpak
flatpak run --env=QT_QPA_PLATFORM=offscreen --env=QT_QPA_PLATFORMTHEME= \
  --command=python3 --filesystem=home --filesystem=/tmp org.kde.krita \
  loomis_head/test_ui_offscreen.py                                # 16 tests in 0.7.15
flatpak run --env=QT_QPA_PLATFORM=offscreen --env=QT_QPA_PLATFORMTHEME= \
  --command=python3 --filesystem=home --filesystem=/tmp org.kde.krita \
  loomis_head/test_migration_compat.py                            # 6 tests in 0.7.15

cd .. && unzip -l release/loomis-head-guide-0.7.15.zip | grep -E 'models|asaro|qt_compat'
unzip -l release/loomis-head-guide-0.7.15.zip | grep -E '\.bak|__pycache__|\.pyc|guides\.json'
```

The patch is verified on a clean export, not on the working tree:

```bash
rm -rf /tmp/apply && mkdir -p /tmp/apply
git archive b8a762d | tar -x -C /tmp/apply
cd /tmp/apply && git init -q . && git add -A && git commit -qm base
git apply --check -p1 /path/to/release/loomis-head-guide-0.7.15.patch
git apply -p1 /path/to/release/loomis-head-guide-0.7.15.patch
cd loomis_head && python3 -m unittest test_generator test_asaro   # 160 OK
```
