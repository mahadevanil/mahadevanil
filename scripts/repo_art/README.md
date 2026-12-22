# Project README art

Animated SVG diagrams for my project READMEs, in the same palette, font and
light/dark x wide/mid/narrow scheme as the profile. Each script writes into a
local clone of the project repo, under `docs/readme/`.

```
python scripts/repo_art/urologic.py ../urologic-cytology-ai
python scripts/repo_art/can_ids.py ../can-intrusion-detection
python scripts/repo_art/acor.py ../acor
python scripts/repo_art/recall_desk.py ../recall-desk
```

It prints the `<picture>` block for each image, to paste into that README.
Numbers in the art are copied from the project's own README tables; when a
result changes, update the constants at the top of the script and rerun.

`art.py` holds the shared pieces (boxes, arrows, number tiles, chips, the
reduced-motion rule). Unlike the profile images, these are drawn once and not
rebuilt by the daily workflow.
