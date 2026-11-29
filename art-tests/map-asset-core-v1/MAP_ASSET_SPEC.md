# MAP ASSET CORE V1.0 — pilot specification

Status: pilot art delivery with the owner's additional five houses and dig-up chest. Visual acceptance is pending. No gameplay or engine source is changed.

## Engine basis and scale

Read the current Canvas engine at commit 225bb7adf2f880068eb258306b077913c11c4540 before export: repeating ground texture, PROP_DEFS display size/anchor, sorted props, ellipse collision and existing canopy fade. Existing oak is approximately 238×275 world pixels and hero radius is 14. Use 64×64 tiles; the existing painted-map collision grid (100×80) is a separate system and is not replaced by this pack.

Each metadata file declares sizePx, anchorPx and displaySizeWorld. Anchors and polygon vertices use **source asset pixels**; object x/y and display dimensions use world pixels. For an object placed at (x,y), transform a vertex (u,v) using:
worldX = x + (u-anchorPx[0])*displayWidth/sizePx[0]
worldY = y + (v-anchorPx[1])*displayHeight/sizePx[1]

Trees use a 512×512 shared canvas displayed at 256×256; houses use 512×512 displayed at 320×320; rocks/chest 256×256 displayed at 128×128; bridge 512×256 displayed at 384×192. Shared canvases preserve part registration. These are authoring defaults subject to visual review.

## Layers and object groups

Render ground and decoration, then shadow, then entities sorted by root Y. Keep parts of a tree/house grouped at foundation Y in declared order. A canopy or roof is a foreground-capable part, not an unconditional screen-wide overlay. When a rear character is inside its occlusion polygon, fade that part to 0.35; leave trunk/body solid. Canopies and roofs have no collision. Tree folders contain trunk.png, canopy.png, shadow.png, assembled.png and metadata.json. Houses contain body.png, roof.png, assembled.png and metadata.json. Roofless bodies are cutaway art, not furnished playable interiors. House doors are visual anchor hints; interiorGameplay=false.

Bridge deck is ground; rail_back and rail_front are sorted at rootY-34 and rootY+46. Apply its walkable override to water before applying railing/other solid collision. Its collision is narrow railing-foot polygons, not its sprite rectangle. Per-part layer/sort information lives in metadata.

## Tile selection and water

Corner-Wang bit order is NW=1, NE=2, SE=4, SW=8. A single shared grid of vertex material bits selects each cell's case 0..15. Grass/dirt: bit 0=grass, 1=dirt. River: bit 0=grass bank, 1=water. Do not place random cases without matching adjacent corner bits. Case 0 reuses grass; case 15 reuses the full material. Opposite edges of every legal pair have exactly equal RGBA values in the exported PNGs. Both grass variants share common edge pixels, as do dirt variants.

River cases cover banks, bends, inside/outside corners and junctions through connected tile arrangements. They can outline a pond; bespoke lake artwork is not included. All river cases must share one global animation phase: eight 64×64 frames, 100ms each. Motion is a periodic translation of the generated water texture, edge-normalized at each phase. It is an inexpensive texture loop, not eight individually painted wave frames. Frame phase 8 equals phase 0. No waterfall animation is included.

## Collision and occlusion

Metadata distinguishes collision polygons from occlusion polygons. Tree and rock collisions approximate only their ground footprint with low polygons; engineCompat includes scaled ellipse hints where applicable. Water uses per-tile water-area polygons. House foundations use a trapezoid; roof silhouette is only occlusion. Owners should tune feet clearance during runtime QA.

The current engine does NOT directly import this manifest, arbitrary collision polygons, grouped roof fades or bridge water overrides. Luna/Muse need an adapter. Existing ellipse support does not make the polygon data live automatically. No runtime import, AUTO pathfinding, mobile or combat QA is claimed.

## Chest

decorations/dig_chest contains body, closed lid, open lid and dig decal on aligned 256×256 canvases, plus static state composites. States: hidden, dug, buried, closed, open. Buried preview clips a downward-shifted chest at ground level; assembling only unshifted parts will not reproduce it. No dig animation, reward table, timing, loot or gameplay is implemented. Metadata offers integration hooks only.

## Samples and delivery

samples/*.json contain separate tile cases, objects, reserved NPC/monster positions and navigation-check routes for three 1536×1024 maps: village, forest, meadow_river. previews/*.png are disposable assembly proofs, not fixed runtime backgrounds. Source atlases and prompts are retained under sources/; runtime exports use separate PNG files. Source reference images were extracted from this game's existing packed assets to compare scale/style.

Run tools/validate_pack.py with Python, Pillow and NumPy to inspect references, dimensions, alpha, legal tile edges, aligned composites and delivery hashes. validation-report.json records exported-file checks. sample-checks.json records a standalone raster route/slot check at actor radius 14; this is limited authoring evidence. Owner/Luna visual review remains required before mass production.
