# PR #1 — draft comment (not published)

Thanks, @gusdeyw, for the compact docker layout and for the UI recommendations and fixes in
this PR. The six-tab layout, the Library tab at the end, the 140–240 px preview range and
the 2×2 reset grid are all in.

What we integrated and what we adjusted on top:

- **Apply stays visible.** `Aplicar al lienzo` moved out of Library into the fixed block,
  full width under **View**, because it is the final step of the drawing flow, not a
  library action.
- **Honest minimum.** The real floor is the `.ui` layout at **361 × 373 px** (offscreen,
  9 pt font), so we document that instead of promising 240 × 300. The tab strip scrolls at
  361 px and Library stays reachable; the Features *Show* row clips at 361 px and fits at
  520 px. Tests cover both widths.
- **Performance.** The cranium build (`_circle_on_plane`) was fused with the same IEEE
  order: 480/480 Loomis and 32/32 Asaro SVGs are byte-identical, and p95 drops from 14.85
  to 9.44 ms for features+hair 512 (−36.5%).
- **Two canvas fixes.** The quaternion `w` is clamped before `acos`/`sqrt` (no more
  `math domain error` near ±180), and the redraw composes `N ∘ D ∘ B` so Move/Transform
  from the Move tab no longer returns the head to its previous position or pushes it out
  of the canvas.

All of this is integrated into the 0.7.15 build, and the PR is closed with credit to you.
Thanks again for the contribution.
