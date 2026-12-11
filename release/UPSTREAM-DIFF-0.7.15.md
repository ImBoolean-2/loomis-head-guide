# Upstream diff: 0.5.0 → 0.7.15

This document describes `release/loomis-head-guide-0.7.15.patch`, a cumulative diff of the
imboolean fork on top of **Nedeljko Umjetnik's Loomis Method Head Guide 0.5.0**.

## Base of the diff

- Base commit: `b8a762d` — *Loomis Head Guide 0.5.0: independent fork with multi-head
  state, 3D preview and i18n*.
- Generated with `git diff b8a762d`, with the exclusions listed at the end.
- Size: **39 files, +10720 / −412** lines (665,535 bytes of patch text).
- The patch is cumulative: 0.5.1, 0.6.0, 0.6.1, 0.7.0–0.7.13 and 0.7.14–0.7.15 in one
  step. Apply it on a clean 0.5.0 tree, not on an already-patched one.
- Checked with `git apply --check -p1` on a fresh `b8a762d` export (`APPLY_CHECK_OK`);
  after applying, the unit suite gives **160 OK**
  (`python3 -m unittest test_generator test_asaro`).

The 0.5.0–0.7.13 areas are described in `UPSTREAM-DIFF-0.7.13.md`. This document only
details what 0.7.14 and 0.7.15 add on top; the full patch still contains everything.

## What 0.7.14 adds

### Compact docker layout (PR #1 by gusdeyw)

| Area | Files | What |
| --- | --- | --- |
| Tab layout | `loomis_head/ui/LoomisDocker.ui`, `loomis_head/loomis_head_plugin.py` | Library (presets, Delay, resets) becomes a sixth tab at the end; Settings, Move, Guides, Features and Hair keep their indices. `saveButton` leaves the Library grid and moves to the fixed block under **View**, full width. The three resets form a 2×2 grid inside Library. |
| Preview | `loomis_head/preview.py`, `loomis_head/ui/LoomisDocker.ui` | The 3D preview leaves the fixed 240 px: minimum 140, range 140–240, grows when there is room. |
| Minimum | `loomis_head/loomis_head_plugin.py`, `loomis_head/ui/LoomisDocker.ui` | `DOCKER_MIN_WIDTH/HEIGHT` = 320/340; the effective floor is the `.ui` layout at **361 × 373 px** (offscreen, 9 pt). At 361 px the six tabs scroll and Library stays reachable. |
| Features tab | `loomis_head/features_dialog.py` | The *Show* row uses the 2-column grid from 0.7.13; it clips at 361 px and fits whole at 520 px. |

### Cranium performance (F2)

| Area | Files | What |
| --- | --- | --- |
| `_circle_on_plane` | `loomis_head/loomis_head_generator.py` | The `Vector3` arithmetic is fused component by component with the same IEEE order. Output is byte-identical: 480/480 Loomis SVGs and 32/32 Asaro SVGs. p95 (Flatpak) drops from 14.85 to 9.44 ms for features+hair 512 (−36.5%) and from 8.72 to 5.82 ms for base 512 (−33.3%). |
| Bench | `loomis_head/bench_build_svg.py` (new) | Reproducible p50/p95 table; not part of `unittest` discovery. |

## What 0.7.15 adds

| Area | Files | What |
| --- | --- | --- |
| Quaternion clamp | `loomis_head/euclid.py` | `Quaternion.get_angle_axis` saturates `w` to `[-1, 1]` before `acos`/`sqrt`. A pure rotation from float error (`w = ±(1 + ε)`) raised `ValueError: math domain error` on the rotation slider near ±180. |
| Node transform | `loomis_head/loomis_head_plugin.py` | The redraw captures `N = absoluteTransformation ∘ transformation⁻¹` before deleting the shapes, normalizes the new shapes with `N` so their local returns to the importer base `B`, and uses `N ∘ D ∘ B` for the visible X/Y. Moving the whole layer from the Move tab no longer sends the head back to `A` or outside the canvas. `N` is not persisted (`guides.json` keeps only `D` with `transformIsDelta`); it is re-derived from the `.kra`. |
| Regression tests | `loomis_head/test_generator.py` | Clamp at `w = ±1.0000000000000002`, rotations near ±180 and draw sequences with a node transform (pure move, rotate, scale, combination, previous `D ≠ I`, identity `N`). |
| Migration test | `loomis_head/test_migration_compat.py` (new) | Seeds a 0.7.13 `guides.json`/`settings.json`/`presets.json` under a temporary `XDG_DATA_HOME` that mirrors the Flatpak layout, builds the 0.7.15 docker and checks settings, presets, guides, `layerTransform`, the absence of new persisted keys and that the installer leaves the state folder untouched. |

## Compatibility

No persisted schema change. `guides.json` keeps `transform`/`transformIsDelta`, `models`
and `center`; the head state keeps `positionX/positionY`, `positionUnit`, `layerTransform`
and the model parameters; `presets.json` keeps `layerTransform`/`transformIsDelta`;
`settings.json` keeps `language` and `redrawDelay`. A 0.7.13 installation updates by
importing the ZIP without reconfiguring anything.

## How to apply

```bash
git clone <fork-url> loomis-head-guide
cd loomis-head-guide
git checkout b8a762d

git apply --check release/loomis-head-guide-0.7.15.patch
git apply release/loomis-head-guide-0.7.15.patch

# GNU patch also works (plain text, no binary hunks)
patch -p1 < release/loomis-head-guide-0.7.15.patch
```

The patch creates `loomis_head/models.py`, `asaro.py`, `asaro_mesh.py`,
`asaro_clean_mesh.py`, `qt_compat.py`, `bench_build_svg.py`, `test_asaro.py`,
`test_ui_offscreen.py`, `test_migration_compat.py`, `heads/example-asaro.json`,
`loomis_head/heads/example-asaro.json`, `LICENSE-ASSETS.md` and the CI workflow changes,
and edits the existing sources in place.

If you only want the head engine, take `models.py`, `asaro.py`, `asaro_mesh.py`,
`asaro_clean_mesh.py`, `qt_compat.py`, `euclid.py` and `test_asaro.py`; they do not import
the docker.

## What this patch does NOT include

- `docs/media/`, `release/*.zip`, `release/*.patch` and the release/handoff notes. They are
  excluded so the patch stays code and docs that apply with `patch -p1`.
- **The Grimoire of Color plugin.** Loomis only detects `grimorio.json`, lists its
  characters and writes the `head` block with a `.bak`. No Grimoire code ships here.
- **The directional light / shadow.** It existed in 0.6.0 and was removed in 0.6.1.
- **No Krita C++ changes.** The undo limitation is documented, not fixed.

## License

- Project: **GPL-3.0-only** (`LICENSE`). Contributions are accepted under the same license.
- `euclid.py`: **LGPL-2.1** (upstream file, kept as is apart from the clamp).
- **Asaro mesh**: **CC BY 4.0**, not relicensed as GPL. Derivative of "Asaro-head" by
  **ivan4akir** (CC BY 4.0), design by **John Asaro**. Keep the attribution and the
  modification notice (`LICENSE-ASSETS.md`).
- Lineage: Loomis Head Generator by **lm0ss** (2025) → Loomis Method Head Guide by
  **Nedeljko Umjetnik** (2026) → this fork by **imboolean** (2026).
