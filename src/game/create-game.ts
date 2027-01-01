import { readHorizon, readLand, readLandmarks, readPlaces, readStreets } from '../city/city-files.ts'
import { decodeLand, decodeSea } from '../city/land.ts'
import { Controls } from '../controls/controls.ts'
import { Hud } from '../hud/hud.ts'
import { Notices } from '../hud/notices.ts'
import { JobBoard } from '../jobs/job-board.ts'
import { JobGivers } from '../jobs/job-givers.ts'
import { JobPlaces } from '../jobs/job-places.ts'
import { MapPainter } from '../map/map-painter.ts'
import { Minimap } from '../map/minimap.ts'
import { Beacon } from '../navigation/beacon.ts'
import { Guide } from '../navigation/guide.ts'
import { ParrotHunt } from '../parrots/parrot-hunt.ts'
import { decodePlaces } from '../places/place.ts'
import { Progress } from '../progress/progress.ts'
import { StreetNetwork } from '../streets/street-network.ts'
import { decodeStreets } from '../streets/street.ts'
import { Activities } from './activities.ts'
import { createMenu } from './create-menu.ts'
import { createSettings, qualityPreference } from './create-settings.ts'
import { Game } from './game.ts'
import { QUALITY } from './quality.ts'
import { Resolution } from './resolution.ts'
import { sharedPlace } from './share-place.ts'
import { World } from './world.ts'

/** Praza da Ferraría, beside A Peregrina. */
const FIRST_PLACE = { x: -40, z: -12 }

/** Loads the city and puts every part of the game together. */
export async function createGame(canvas: HTMLCanvasElement, showProgress: (fraction: number) => void): Promise<Game> {
  const [streetsFile, land, placesFile, landmarks, horizon] = await Promise.all([
    readStreets(),
    readLand(),
    readPlaces(),
    readLandmarks(),
    readHorizon(),
  ])
  showProgress(0.2)
  const quality = QUALITY[qualityPreference.get()]
  const streets = new StreetNetwork(decodeStreets(streetsFile))
  const places = decodePlaces(placesFile)
  const world = await World.create(canvas, { streets, places, landmarks, horizon }, quality)
  const { player, scene, models, terrain } = world
  const parrots = await ParrotHunt.create(scene, models, places, streets, terrain)
  showProgress(0.4)

  const progress = new Progress(FIRST_PLACE)
  const notices = new Notices()
  const guide = new Guide(streets)
  const beacon = new Beacon(terrain)
  scene.add(beacon)
  const board = new JobBoard(new JobPlaces(places, streets))
  const jobGivers = new JobGivers(world.people, world, world.striking)
  scene.add(jobGivers)
  const activities = new Activities(board, parrots, player, guide, progress, notices)
  const painter = new MapPainter(decodeLand(land), decodeSea(land), streets.streets)
  const settings = createSettings(world, (isOn) => game.sound?.setOn(isOn))
  const parrotCount = parrots.parrots.length
  const menu = createMenu({ world, streets, places, painter, guide, board, progress, parrotCount, notices, settings })
  const controls = new Controls()
  const minimap = new Minimap(painter, quality.minimapPixels, () => controls.press('map'))
  const hud = new Hud(streets, minimap, controls)
  const resolution = new Resolution(world.renderer, quality.highestPixelRatio)

  const game: Game = new Game(canvas, controls, { world, jobGivers, hud, menu, minimap, guide, beacon, activities, progress, resolution })
  document.body.append(hud.content, game.touch.content, notices.content, menu.content)
  const { x, z } = sharedPlace() ?? progress.position
  world.appearAt(x, z)
  return game
}
