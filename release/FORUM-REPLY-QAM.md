Fixed in 0.5.1 — thanks for reporting both issues, and sorry for the trouble.

Two separate bugs were involved:

- **Quick actions stopped working (Quick Access Manager).** The panel was using an internal name that Krita's quick-action tools also look for. When they asked the panel for its list of actions, they got something that was not a list, so the scan failed and every quick action (clipping masks, grouping layers, and the rest) stopped working. It was a bug on our side, not in Krita or in Quick Access Manager. It is fixed since 0.5.1, and I added a check so it cannot come back.
- **Hiding the mouth line or the ears did nothing.** After switching heads, the feature panel was writing to the previous head instead of the active one, so the checkbox changed but the drawing did not. This is also fixed in 0.5.1.

Please update to the current release (0.7.13), restart Krita, and both should work again. Tell me if anything still misbehaves.
