# Architecture

The folders say what the project is about: a city, its streets, its people, driving, jobs. Technical words like "utils", "services" or "managers" are not used, because they say nothing about what is inside.

## The parts

```
city-data/     builds the city from public data (runs on your computer)
city-format/   the file format both sides agree on
src/           the game (runs in the browser)
modeling/      landmarks, venues, monuments, vehicles, furniture and people
inspection/    walks every street and reports what is wrong or in the way
```

`city-data` and `src` never import from each other. They only share `city-format`, so either can change freely as long as the format holds. `inspection` reads the finished city with the game's own code, so it finds what a player would find.

## city-data

```
sources/  →  streets/, bridges/, buildings/, ground/, shops/...  →  build/
download     understand                                             write
```

- `sources/` knows web services and file formats, and nothing about the game.
- Each part of the city has its folder: `streets`, `bridges`, `buildings`, `facades`, `ground`, `shops`, `landmarks`, `plants`, `barriers`, `furniture` and `parking`.
- `shops/corrections.json` fixes what the lists of shops get wrong. Every correction names the page it comes from. `shops/send-home.ts` moves each shop to the door of its address, because the points in the lists are often a building or a street away.
- `squares/` has the squares traced by hand from the aerial photo, such as the Praza de Barcelos. Their lawns, paving, trees and benches replace what the map and the laser know there.
- `geography/` has the shared mathematics: projection, polygons, colors.
- `build/` writes the files and holds the two commands.

## src

| Folder | What lives there |
|---|---|
| `game` | Puts everything together. The only folder that knows all the others |
| `tiles`, `city` | Load the city around the player, in background threads |
| `ground`, `buildings`, `shops`, `barriers`, `streets`, `trees`, `landmarks`, `sky` | What the city is made of |
| `player`, `walking`, `driving`, `camera`, `controls` | What the player does |
| `people`, `falls`, `traffic`, `parking` | Who else is around, and what happens when they are hit |
| `jobs`, `parrots`, `progress` | Reasons to play |
| `map`, `navigation`, `places` | Finding the way |
| `hud`, `menu`, `welcome`, `interface`, `language`, `sound` | What the player sees and hears |
| `geometry`, `models` | Shapes and model files used by several of the above |

A feature keeps its logic, its styles and its tests in its own folder.

## Decisions

**Plain three.js and TypeScript, no framework.** The interface is a handful of panels over a canvas. A framework would add weight without removing any code.

**WebGL 2.** It works on nearly every phone in use. WebGPU still doesn't.

**One draw per tile.** All the buildings of a tile are one mesh, and all its ground is another. Windows, balconies and roof tiles are drawn by the material instead of being images, so there is nothing to download. A full view takes 80 to 170 draws.

**The city is data, not a model.** Tiles are small JSON files, and each browser builds its own meshes. The whole city takes about 2 MB compressed. As a 3D model it would take hundreds.

**Light painted on the rooms.** The venues have dozens of neon tubes and lamps. Blender works out their light once and stores it in the colors of the walls, so a phone draws a room as cheaply as a wall. The inside of a bar is its own file, downloaded when someone comes near.

**Venues in other people's buildings.** A bar or shop says which part of a building it takes, and that building loses its ground floor there and keeps the rest. A room below the street also takes the ground away above it.

**Floors as triangles.** Landmarks list the triangles people can stand on. They count as solid ground, except in landmarks with rooms, where a floor only holds those who climbed to it.

**Own collisions and driving.** Walls are line segments and the ground is a grid of heights. A physics engine would weigh more than the city.

**Falling bodies only while they fall.** People follow recorded motions. Someone who is hit becomes 17 points held together by their bones until they get up, so a crowd costs nothing extra. Vehicles are measured from their own models, so people roll over the bonnet they see.

**Paving as a plan.** Each tile paints a small plan that says what every spot is paved with and which way the street runs. The ground's material draws the joints from it, sharp at any distance and with no images to download. Where each surface ends is drawn as shapes in a second texture, because the cells of the plan would show as steps.

**One ground for everyone.** The game, the city build and Blender split each square of the ground along its flatter diagonal, by the rule in `city-format/ground-squares.ts`, so walls and models meet the ground they were built on. `pnpm city` also refreshes the ground that the landmark models stand on.

**Kerbs without geometry.** The ground's material shifts pavements towards the eye by the height of a kerb, and draws the side of the kerb where the road ends. The ground itself stays flat for feet and wheels.

**The clearest line.** The map and the Cadastre disagree by a metre or so. `clearStreets` looks at each street as a whole and finds the line beside it with the most room and the fewest bends, because moving points one by one makes zigzags.

**Streets agree on their height.** The survey gives touching streets slightly different heights. `joinLevels` moves them together a little at a time, within the slopes real streets have.

**Data in the address.** Data files carry the version of the city in their address, so browsers can keep them and still get updates. Cloudflare sends the same caching header with a missing file, so the header asks browsers to check again in the background instead of never.

**Jobs are people.** An offer is someone standing at a real place, and the street, the map, the minimap and the menu all show the same list from `JobBoard`. The menu only marks the way to them, so the work starts in the street.

**One way to act.** Keys, buttons on the screen and controllers all press an `Action` in `Controls`, and the game decides what it means. A prompt is a button that presses the same action as its key.

**Photos of the real vehicles.** The garage takes its pictures from the models in the game, when it is first opened, so they never differ and there is nothing to download.

**Specs next to the code.** `openspec/specs` says what the game does. A change starts there, and the code follows.

## Worth improving

- `game/world.ts` creates and updates every part of the scene. If it grows, split its creation from its updates.
- `TileView` receives its materials one by one. When a new kind of scenery appears, give each kind one interface to build and dispose of itself.
