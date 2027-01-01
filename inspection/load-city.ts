import { readdir, readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { tileOrigin } from '../city-format/area.ts'
import type { HorizonFile, LandmarkRecord, StreetsFile, TileFile } from '../city-format/city.ts'
import { BarrierMesh } from '../src/barriers/barrier-mesh.ts'
import { buildBarriers } from '../src/barriers/build-barriers.ts'
import { buildBuildings } from '../src/buildings/build-buildings.ts'
import { WallCollisions } from '../src/buildings/wall-collisions.ts'
import { Footing } from '../src/ground/footing.ts'
import { decodeHeights } from '../src/ground/height-patch.ts'
import { Terrain } from '../src/ground/terrain.ts'
import { Cellars } from '../src/landmarks/cellars.ts'
import { LandmarkFloors } from '../src/landmarks/landmark-floors.ts'
import { segmentsOf } from '../src/landmarks/landmark-walls.ts'
import { buildPiers } from '../src/streets/bridge-piers.ts'
import { BridgeMesh } from '../src/streets/bridge-mesh.ts'
import { railBridge, wallsOfRails } from '../src/streets/bridge-rails.ts'
import { decodeStreets, type Street } from '../src/streets/street.ts'
import { StreetNetwork } from '../src/streets/street-network.ts'

const CITY = join(import.meta.dirname, '../public/city')

export type WallKind = 'building' | 'barrier' | 'railing' | 'landmark'

export interface InspectedCity {
  streets: Street[]
  terrain: Terrain
  footing: Footing
  walls: Record<WallKind, WallCollisions>
}

/** The whole city at once, with the same walls and ground that the game has around the player. */
export async function loadCity(): Promise<InspectedCity> {
  const [streetsFile, horizon, landmarks] = await Promise.all([
    read<StreetsFile>('streets.json'),
    read<HorizonFile>('horizon.json'),
    read<LandmarkRecord[]>('landmarks.json'),
  ])
  const streets = decodeStreets(streetsFile)
  const terrain = new Terrain(horizon)
  const walls: Record<WallKind, WallCollisions> = {
    building: new WallCollisions(),
    barrier: new WallCollisions(),
    railing: new WallCollisions(),
    landmark: new WallCollisions(),
  }
  const names = await readdir(join(CITY, 'tiles'))
  await Promise.all(names.map(async (name) => {
    const [column, row] = name.replace('.json', '').split('-').map(Number)
    const file = await read<TileFile>(`tiles/${name}`)
    const heights = decodeHeights(file.heights)
    const [left, top] = [tileOrigin(column), tileOrigin(row)]
    const trim = new BarrierMesh()
    terrain.addPatch(column, row, heights)
    walls.building.add(name, Float32Array.from(buildBuildings(file.buildings, heights, trim).walls), left, top)
    walls.barrier.add(name, Float32Array.from(buildBarriers(file.barriers, heights, trim)), left, top)
  }))
  const bridges = streets.filter(({ deck }) => deck)
  const railings = bridges.flatMap((bridge) => [
    ...wallsOfRails(railBridge(bridge), bridge, 0, 0),
    ...buildPiers(new BridgeMesh(0, 0), bridge, 0.7, 0, 0),
  ])
  walls.railing.add('all', Float32Array.from(railings), 0, 0)
  for (const landmark of landmarks) walls.landmark.add(landmark.id, segmentsOf(landmark), 0, 0)
  return { streets, terrain, footing: new Footing(terrain, new StreetNetwork(streets), new LandmarkFloors(landmarks), new Cellars(landmarks)), walls }
}

async function read<T>(name: string): Promise<T> {
  return JSON.parse(await readFile(join(CITY, name), 'utf8'))
}
