# Old-map tree style study v1

One new tree based on the round, bright green clustered foliage and short trunks in the original forest maps. This is a style study, separate from the accepted/pending map-core pilot; it does not replace that pack or claim full catalog completion.

- Source reference: art-tests/maps-anh-do/map/map_1.png (old game map, already in this repository). Also inspected map_2/map_3 file inventory; the visual style decision uses map_1.
- New artwork: source-atlas.png, generated with built-in ImageGen using map_1 as a style reference. No local ComfyUI/SDXL models used.
- Export: trunk.png, canopy.png, shadow.png, each transparent 512×512 at assembled registration.
- Assembly: assembled.png; comparison.png places a crop of the old map beside the new tree on light/dark backgrounds.
- Default world display 256×256; root source anchor (256,464), displayed anchor (128,232).
- Collision is a small 12-vertex ground-foot ellipse. Canopy occlusion is a conservative rectangular bound, marked approximate for later refinement; no canopy collision.
- Prompt: prompt.txt.
- No runtime code, gameplay or existing art changed. Await owner/Luna visual approval before producing more in this style.

Mechanical export crops meaningful atlas cells, preserves generated alpha within them, resizes and registers layers. Very low-alpha atlas noise outside each meaningful crop is discarded. Parts are not redrawn by code.
