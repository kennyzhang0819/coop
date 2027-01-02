# How strong the colours are

Three strengths of one look, for the owner to choose from: `-- colour=now`, `colour=1` (moderate), `colour=2` (bold). The game starts with `USUAL` in `view/colour.gd`, still `now`.

All numbers are in `view/colour.gd`; `view/shaders3d/colour.gdshaderinc` uses them. Nothing is baked and there is no filter over the picture:

- **Units and houses** (`painted_unit`): chroma and contrast up, deeper shade, and the sun tans them less. Whites and golds keep their drawing, pale materials and skin are held back.
- **The land** (`lay`, so ground, cliffs, trees, water and melt): deeper darks, a little chroma, less yellow in the greens; sand and brown stone are held back, so that units stand out.
- **Effects** (`vivid`): more colour at the same brightness.

Measured on the mesa, castle and roof against sand, `now` being 1: chroma of houses 1.25 to 1.42 in 1 and 1.43 to 1.48 in 2, of the sand 1.14 in both; the sand is 2 and 4% darker.

The portraits in the HUD are pictures taken with `now`: after a choice, take them again (`tools/hud/faces.gd`).

![Moor](images/colour/moor.jpg)
![Foundry](images/colour/foundry.jpg)
![Mesa](images/colour/mesa.jpg)
![Moor at night](images/colour/night.jpg)
