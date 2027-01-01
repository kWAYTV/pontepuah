import type { SurfaceKind } from '../../city-format/city.ts'
import type { BarrierMesh } from '../barriers/barrier-mesh.ts'
import type { MeshData } from '../geometry/mesh-data.ts'
import { BridgeMesh, type Profile } from './bridge-mesh.ts'
import { buildPiers } from './bridge-piers.ts'
import { EMBANKMENT_DEPTH, type RailPiece, KERB, RAIL_HEIGHT } from './bridge-rails.ts'
import { heightAlong } from './height-along.ts'
import { isShared, type Street } from './street.ts'
import { positionAt } from './walk-along.ts'

const LONG_BRIDGE = 40
const RAIL_WIDTH = 0.25
const DASH = { length: 3.5, gap: 5.5, width: 0.14 }

const SURFACES: Record<SurfaceKind, number[]> = {
  asphalt: [17, 17, 19],
  tiles: [112, 107, 98],
  slabs: [112, 107, 98],
  sett: [84, 80, 74],
  concrete: [120, 118, 112],
  gravel: [122, 108, 84],
  earth: [88, 70, 48],
  wood: [104, 76, 48],
}
const GRANITE = [92, 84, 72]
const CONCRETE = [150, 147, 140]
const PAINT = [225, 225, 218]
const IRON = [52, 58, 60]
const STEEL = [150, 155, 158]
const FAST_KINDS = new Set(['motorway', 'trunk'])

/** Deck, piers and railings of the bridges that start in a tile. Positions are from the tile's corner. */
export function buildBridges(
  bridges: { bridge: Street; rails: RailPiece[] }[],
  left: number,
  top: number,
  trim: BarrierMesh,
): { mesh: MeshData; walls: number[] } {
  const mesh = new BridgeMesh(left, top)
  const walls: number[] = []
  for (const { bridge, rails } of bridges) {
    const half = bridge.width / 2 + KERB
    const isLarge = bridge.length > LONG_BRIDGE && bridge.width > 5
    const thickness = isLarge ? 1.5 : 0.7
    mesh.ribbon(bridge, [[-half, 0], [half, 0]], SURFACES[bridge.surface])
    if (bridge.isEmbankment) mesh.ribbon(bridge, [[half, 0], [half, -EMBANKMENT_DEPTH], [-half, -EMBANKMENT_DEPTH], [-half, 0]], GRANITE)
    else mesh.ribbon(bridge, undersideOf(half, thickness, isLarge), CONCRETE)
    if (!isShared(bridge) && bridge.width > 3) paintLines(mesh, bridge)
    for (const rail of rails) addRail(mesh, trim, rail, FAST_KINDS.has(bridge.kind), left, top)
    walls.push(...buildPiers(mesh, bridge, thickness, left, top))
  }
  return { mesh: mesh.toMeshData(), walls }
}

/** Large bridges are a box under wings that hold the edges of the road. */
function undersideOf(half: number, thickness: number, isLarge: boolean): Profile {
  if (!isLarge) return [[half, 0], [half, -thickness], [-half, -thickness], [-half, 0]]
  const [edge, box] = [0.35, half * 0.55]
  return [[half, 0], [half, -edge], [box, -edge - 0.2], [box * 0.9, -thickness], [-box * 0.9, -thickness], [-box, -edge - 0.2], [-half, -edge], [-half, 0]]
}

function paintLines(mesh: BridgeMesh, bridge: Street) {
  const edge = bridge.width / 2 - 0.25
  for (const side of [-edge, edge]) mesh.ribbon(bridge, [[side - 0.07, 0.03], [side + 0.07, 0.03]], PAINT)
  if (bridge.width < 5) return
  for (let start = 1; start + DASH.length < bridge.length; start += DASH.length + DASH.gap) {
    const ends = [start, start + DASH.length]
    const path = Float32Array.from(ends.flatMap((along) => {
      const { x, z } = positionAt(bridge.path, along)
      return [x, z]
    }))
    const deck = Float32Array.from(ends, (along) => heightAlong(bridge, along)!)
    mesh.ribbon({ path, deck }, [[-DASH.width / 2, 0.03], [DASH.width / 2, 0.03]], PAINT)
  }
}

function addRail(mesh: BridgeMesh, trim: BarrierMesh, { a, b }: RailPiece, isFast: boolean, left: number, top: number) {
  const path = Float32Array.of(a.x, a.z, b.x, b.z)
  const deck = Float32Array.of(a.y, b.y)
  const height = isFast ? RAIL_HEIGHT - 0.15 : 0.18
  const half = RAIL_WIDTH / 2
  mesh.ribbon({ path, deck }, [[-half, 0], [-half, height], [half, height], [half, 0]], CONCRETE)
  if (isFast) mesh.ribbon({ path, deck }, [[-0.05, height + 0.12], [-0.05, height + 0.24], [0.05, height + 0.24], [0.05, height + 0.12], [-0.05, height + 0.12]], STEEL)
  else {
    const foot = ({ x, y, z }: RailPiece['a']) => ({ x: x - left, y: y + height, z: z - top })
    trim.bars(foot(a), foot(b), RAIL_HEIGHT, IRON)
  }
}
