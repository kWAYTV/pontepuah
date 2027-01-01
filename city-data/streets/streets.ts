import { isInsideArea } from '../../city-format/area.ts'
import type { StreetKind, SurfaceKind } from '../../city-format/city.ts'
import { densify } from '../geography/densify.ts'
import { fromLatLon, type Point } from '../geography/projection.ts'
import type { MapElement, Tags } from '../sources/openstreetmap.ts'
import { classify, isOneway, isRoundabout } from './street-kinds.ts'
import { readSidewalks, type SidewalkTags } from './sidewalk-tags.ts'
import type { Sidewalks } from './sidewalks.ts'
import { surfaceOf } from './street-surfaces.ts'

export const BRIDGE_POINT_SPACING = 6

export interface Street {
  from: number
  to: number
  kind: StreetKind
  width: number
  name: string
  oneway: boolean
  isRoundabout: boolean
  /** The posted limit in km/h. */
  limit?: number
  /** Whether the width is a typical one, because nobody has measured it. */
  isWidthGuessed: boolean
  surface: SurfaceKind
  /** What the map says about its pavements. */
  sidewalkTags: SidewalkTags
  /** Only in town. */
  sidewalks?: Sidewalks
  bridge: boolean
  /** Bridges that are really streets on top of a retaining wall. */
  isEmbankment?: true
  nodes: number[]
  points: Point[]
}

/** Streets cut at every junction. `from` and `to` are OpenStreetMap node ids. */
export function readStreets(elements: MapElement[]): Street[] {
  const ways = elements.filter(isUsableWay)
  const junctions = findJunctions(ways)
  return ways
    .flatMap((way) => cutAtJunctions(way, junctions))
    .map((street) => (street.bridge ? { ...street, points: densify(street.points, BRIDGE_POINT_SPACING) } : street))
}

function isUsableWay({ type, tags, geometry }: MapElement): boolean {
  if (type !== 'way' || !tags || !geometry || !classify(tags)) return false
  const underground = (tags.tunnel === 'yes' || Number(tags.layer) < 0) && tags.bridge === undefined
  return !underground
}

function findJunctions(ways: MapElement[]): Set<number> {
  const seen = new Set<number>()
  const junctions = new Set<number>()
  for (const way of ways) {
    for (const node of way.nodes!) {
      if (seen.has(node)) junctions.add(node)
      seen.add(node)
    }
  }
  return junctions
}

function cutAtJunctions(way: MapElement, junctions: Set<number>): Street[] {
  const tags = way.tags!
  const { kind, width } = classify(tags)!
  const reversed = tags.oneway === '-1'
  const nodes = reversed ? way.nodes!.toReversed() : way.nodes!
  const points = (reversed ? way.geometry!.toReversed() : way.geometry!).map(fromLatLon)
  const shared = {
    kind,
    width,
    name: nameOf(tags),
    oneway: reversed || isOneway(tags),
    isRoundabout: isRoundabout(tags),
    ...(Number(tags.maxspeed) > 0 && { limit: Number(tags.maxspeed) }),
    isWidthGuessed: !tags.width && !tags.lanes,
    surface: surfaceOf(tags, kind),
    sidewalkTags: readSidewalks(tags),
    bridge: tags.bridge !== undefined && tags.bridge !== 'no',
  }

  const streets: Street[] = []
  let start = 0
  const finish = (end: number) => {
    if (end > start) {
      streets.push({
        ...shared,
        from: nodes[start],
        to: nodes[end],
        nodes: nodes.slice(start, end + 1),
        points: points.slice(start, end + 1),
      })
    }
  }
  points.forEach(({ x, z }, i) => {
    if (!isInsideArea(x, z)) {
      finish(i - 1)
      start = i + 1
    } else if (i > start && (i === points.length - 1 || junctions.has(nodes[i]))) {
      finish(i)
      start = i
    }
  })
  return streets
}

function nameOf(tags: Tags): string {
  return tags['name:gl'] ?? tags.name ?? tags.ref ?? ''
}
