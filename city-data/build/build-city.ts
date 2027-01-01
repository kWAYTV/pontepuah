import { mkdir, rm, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { gzipSync } from 'node:zlib'
import { correctShops } from '../shops/correct-shops.ts'
import { railShore, readBarriers } from '../barriers/barriers.ts'
import { withoutModelled } from '../barriers/without-modelled.ts'
import { readDescribedFacades } from '../facades/described-facades.ts'
import { digUnderpasses } from '../bridges/underpasses.ts'
import { laySidewalks } from '../streets/sidewalks.ts'
import { WallDistance } from '../buildings/wall-distance.ts'
import { untangle } from '../furniture/untangle.ts'
import { lightStreets } from '../furniture/street-lamps.ts'
import { endAtBuildings } from '../streets/indoor-roads.ts'
import { clearStreets } from '../streets/clear-streets.ts'
import { readFurniture } from '../furniture/surveyed-furniture.ts'
import { furnishShopfronts } from '../furniture/terraces.ts'
import { parkCars } from '../parking/parked-cars.ts'
import { parkPatrols } from '../parking/patrol-cars.ts'
import { findBlindWalls } from '../buildings/blind-walls.ts'
import { levelBridges } from '../bridges/bridges.ts'
import { cadastreOutlines, unregisteredOutlines } from '../buildings/building-outlines.ts'
import { readBuildings } from '../buildings/buildings.ts'
import { readCrossings } from '../streets/crossings.ts'
import { joinLevels } from '../streets/join-levels.ts'
import { readLand } from '../ground/land.ts'
import { saveGroundPatches } from '../landmarks/ground-patches.ts'
import { digUnderFloors } from '../landmarks/dig-under-floors.ts'
import { openingsOf, readVenues, terracesOf } from '../landmarks/venues.ts'
import { readLandmarks, settleLandmarks } from '../landmarks/landmarks.ts'
import { OccupiedGround } from '../plants/occupied-ground.ts'
import { NearbyStreets } from '../streets/nearby-streets.ts'
import { revealViaducts } from '../bridges/hidden-viaducts.ts'
import { readMonuments, settleMonuments } from '../landmarks/monuments.ts'
import { naturalGround } from '../ground/natural-ground.ts'
import { openGroundFloors } from '../buildings/open-ground-floors.ts'
import { openPassages } from '../buildings/passages.ts'
import { raiseStreets } from '../bridges/raised-streets.ts'
import { digUnderDecks } from '../bridges/dig-under-decks.ts'
import { placePiers } from '../bridges/piers.ts'
import { RailGaps } from '../bridges/rail-gaps.ts'
import { landingHeights, profileStreets } from '../streets/street-profile.ts'
import type { Point } from '../geography/projection.ts'
import { readPlaces } from '../shops/places.ts'
import { readSea } from '../ground/sea.ts'
import { sendHome } from '../shops/send-home.ts'
import { placeShopfronts } from '../shops/shopfronts.ts'
import { readShops, type Shop } from '../shops/shops.ts'
import { readStreets } from '../streets/streets.ts'
import { prepareGround } from '../ground/terrain.ts'
import { findTrees } from '../plants/trees.ts'
import { readAerialPhoto } from '../sources/aerial-photo.ts'
import { readBusinesses } from '../sources/businesses.ts'
import { readDoors } from '../sources/doors.ts'
import { readCadastre } from '../sources/cadastre.ts'
import { readElevation } from '../sources/elevation.ts'
import { readFacadeColors } from '../sources/facade-colors.ts'
import { readOpenStreetMap, readStreetObjects } from '../sources/openstreetmap.ts'
import { readSurfaceHeights } from '../sources/surface-heights.ts'
import { horizonFile, landFile, placesFile, streetsFile } from './city-files.ts'
import { fillPits, readDrawnSquares, redrawLand, replantSquares } from '../squares/drawn-squares.ts'
import { tileFiles } from './tile-files.ts'

const OUTPUT = join(import.meta.dirname, '../../public/city')

const [map, elevation, cadastre, heightAt, plantHeightAt, photoAt, facades, modelled, venues, businesses, doors, described, monuments, objects, squares] = await Promise.all([
  readOpenStreetMap(),
  readElevation(),
  readCadastre(),
  readSurfaceHeights('buildings'),
  readSurfaceHeights('plants'),
  readAerialPhoto(),
  readFacadeColors(),
  readLandmarks(),
  readVenues(),
  readBusinesses(),
  readDoors(),
  readDescribedFacades(),
  readMonuments(),
  readStreetObjects(),
  readDrawnSquares(),
])
const landmarks = [...modelled, ...venues]
const replaced = new Set(landmarks.flatMap(({ references }) => references))

const sea = readSea(map)
const land = redrawLand(readLand(map), squares)
const groundAt = fillPits(naturalGround(elevation), squares)
const registered = cadastreOutlines(cadastre.parts)
const standing = readBuildings(
  cadastre.buildings,
  [...registered.filter(({ reference }) => !replaced.has(reference)), ...unregisteredOutlines(map, registered)],
  { heightAt, photoAt, facades, described },
)
/** Where the landmarks stand, for whatever must not be built or planted there. */
const landmarkGround = registered.filter(({ reference }) => replaced.has(reference))
const outlines = [...standing, ...landmarkGround]
const walls = new WallDistance(outlines)
const mapped = laySidewalks(clearStreets(endAtBuildings(revealViaducts(readStreets(map), groundAt), outlines), outlines), walls, map)
const buildings = openGroundFloors(openPassages(standing, mapped), openingsOf(venues))
const shapeGround = prepareGround(groundAt, sea, land)
const surveyed = joinLevels(profileStreets(mapped, groundAt))
const spans = levelBridges(mapped, shapeGround(surveyed), landingHeights(surveyed))
const levels = digUnderpasses(surveyed, spans)
const { streets, profiles, decks: walled } = raiseStreets(mapped, levels, shapeGround(levels))
const terrain = shapeGround(profiles)
const decks = new Map([...spans, ...walled])
digUnderDecks(decks, profiles, terrain)
const settled = settleLandmarks(landmarks, terrain)
const moved = await saveGroundPatches(terrain)
if (moved.length > 0) console.log(`The ground has changed under these landmarks. Build their models again: ${moved.join(' ')}`)
digUnderFloors(settled, terrain)
const streetsBelow = new NearbyStreets(streets.filter(({ bridge }) => !bridge))
const railGaps = new RailGaps(streets, decks, terrain)
const bridges = new Map(
  [...decks].map(([street, deck]) => [
    street,
    { deck, piers: street.isEmbankment ? [] : placePiers(street, deck, terrain, streetsBelow), railGaps: railGaps.of(street, deck) },
  ]),
)
const occupied = new OccupiedGround([...buildings, ...landmarkGround, ...terracesOf(venues)], streets)
const nearbyStreets = new NearbyStreets(streets)
const isBuilt = (point: Point) => occupied.isBuilt(point)
const isInside = (point: Point) => occupied.isInside(point)
const surveyedTrees = replantSquares(findTrees(map, land, occupied, nearbyStreets, terrain, plantHeightAt), squares)
const solidParts = landmarks.flatMap(({ collision }) => collision.map((ring) => ring.map(([x, z]) => ({ x, z }))))
const mappedBarriers = readBarriers(map, nearbyStreets)
const barriers = [...withoutModelled(mappedBarriers, solidParts), ...railShore(sea, nearbyStreets)]
const shops = sendHome(await correctShops(readShops(map, businesses, described, buildings)), doors)
/** Landmarks and venues have their own fronts in their models. */
const needsFront = ({ name, home }: Shop) => !venues.some(({ shop }) => shop === name) && !(home && replaced.has(home))
const shopfronts = placeShopfronts(shops.filter(needsFront), buildings)
const surveyedFurniture = [...readFurniture(objects, nearbyStreets, monuments, isInside), ...squares.flatMap(({ benches }) => benches), ...furnishShopfronts(shopfronts, land, nearbyStreets, isBuilt)]
const isFree = (point: Point) => !nearbyStreets.isOnRoadway(point) && !isInside(point)
const allFurniture = [...surveyedFurniture, ...lightStreets(streets, (point) => isFree(point) && !nearbyStreets.isStreetWithin(point, 0.25), [...surveyedTrees, ...surveyedFurniture, ...monuments])]
const cars = parkPatrols(parkCars(land, nearbyStreets, isBuilt), map, streets, (point) => !nearbyStreets.isOnRoadway(point) && !isBuilt(point))
const { trees, furniture, parked } = untangle(surveyedTrees, allFurniture, cars, monuments)
const places = readPlaces(map, shops)
const crossings = readCrossings(map, streets)

await rm(OUTPUT, { recursive: true, force: true })
await mkdir(join(OUTPUT, 'tiles'), { recursive: true })
let compressed = 0
await Promise.all([
  save('streets', streetsFile(streets, bridges, crossings)),
  save('land', landFile(land, sea)),
  save('places', placesFile(places)),
  save('landmarks', [...settled, ...settleMonuments(monuments, terrain)]),
  save('horizon', horizonFile(terrain)),
  ...tileFiles(terrain, buildings, findBlindWalls(buildings, landmarkGround), barriers, shopfronts, trees, furniture, parked).map(({ column, row, file }) => save(`tiles/${column}-${row}`, file)),
])

console.table({
  streets: streets.length,
  'on retaining walls': walled.size,
  buildings: buildings.length,
  barriers: barriers.length,
  trees: trees.length,
  furniture: furniture.length,
  'parked cars': parked.length,
  shops: shops.length,
  shopfronts: shopfronts.length,
  places: places.length,
  crossings: crossings.length,
  land: land.length,
  'compressed KB': Math.round(compressed / 1000),
})

async function save(name: string, content: unknown) {
  const json = JSON.stringify(content)
  const size = gzipSync(json).length
  compressed += size
  if (!name.startsWith('tiles/')) console.log(`${name}: ${Math.round(size / 1000)} KB compressed`)
  await writeFile(join(OUTPUT, `${name}.json`), json)
}
