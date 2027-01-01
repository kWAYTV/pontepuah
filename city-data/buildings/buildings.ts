import { isInsideArea } from '../../city-format/area.ts'
import type { BuildingStyle, FacadeRecord } from '../../city-format/city.ts'
import { type Color, luminance, mix, saturate, toHex, withLuminance } from '../geography/color.ts'
import { area, center } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { DescribedFacade } from '../facades/described-facades.ts'
import type { CadastreBuilding } from '../sources/cadastre.ts'
import type { FacadeColors } from '../sources/facade-colors.ts'
import type { PhotoLookup } from '../sources/aerial-photo.ts'
import type { SurfaceLookup } from '../sources/surface-heights.ts'
import type { BuildingOutline } from './building-outlines.ts'
import { measureHeight } from './building-height.ts'
import { measureRoof } from './building-roof.ts'

export interface Building {
  reference: string
  style: BuildingStyle
  floors: number
  /** Metres from the ground to the top of the walls. */
  height: number
  wall?: string
  roof: string
  tiled: boolean
  facade?: FacadeRecord
  rings: Point[][]
  center: Point
  /** Walls of the outer ring that a street goes through. */
  passages?: number[]
}

interface BuildingSurveys {
  heightAt: SurfaceLookup
  photoAt: PhotoLookup
  facades: FacadeColors
  described: Record<string, DescribedFacade>
}

const SMALLEST_PART = 5
const GRANITE: Color = [180, 160, 136]
const PLASTER: Color = [214, 206, 190]
const OLD_TOWN = { x: -110, z: -120, radius: 330 }

export function readBuildings(
  buildings: Map<string, CadastreBuilding>,
  outlines: BuildingOutline[],
  { heightAt, photoAt, facades, described }: BuildingSurveys,
): Building[] {
  return outlines.flatMap(({ rings, ...outline }) => {
    if (rings.length === 0 || area(rings[0]) < SMALLEST_PART) return []
    const middle = center(rings[0])
    if (!isInsideArea(middle.x, middle.z)) return []
    const roof = measureRoof(rings, photoAt)
    const { floors, height } = measureHeight(rings, outline.floors, roof.tiled, heightAt)
    const facade = facades[outline.reference]
    const seen = described[outline.reference]
    const style = styleOf(buildings.get(outline.reference), floors, middle)
    const facadeStyle = facade ? matchStyle(style, facade, floors) : style
    return [
      {
        reference: outline.reference,
        style: facadeStyle,
        floors,
        height,
        ...(facade && { wall: toHex(correctExposure(facade, facadeStyle)) }),
        ...(seen && { wall: seen.wall, facade: facadeOf(seen) }),
        ...roof,
        rings,
        center: middle,
      },
    ]
  })
}

function facadeOf({ material, frame, bays, floors, top }: DescribedFacade): FacadeRecord {
  return { material, frame, bays, floors, top }
}

function styleOf(building: CadastreBuilding | undefined, floors: number, { x, z }: Point): BuildingStyle {
  const year = building?.year ?? 0
  const use = building?.use ?? ''
  const inOldTown = Math.hypot(x - OLD_TOWN.x, z - OLD_TOWN.z) < OLD_TOWN.radius
  if (inOldTown && (year < 1950 || floors <= 4)) return 'granite'
  if (use.includes('industrial')) return floors > 3 ? 'render' : 'industrial'
  if (use.includes('office') || use.includes('publicServices')) return year > 0 && year < 1930 ? 'granite' : 'office'
  if (floors <= 2) return year > 0 && year < 1935 ? 'granite' : 'house'
  if (year >= 1998) return 'modern'
  return year >= 1965 && year % 3 === 0 ? 'brick' : 'render'
}

/** What the photo shows wins over what the year suggests. */
function matchStyle(style: BuildingStyle, wall: Color, floors: number): BuildingStyle {
  const [red, green, blue] = wall
  if (style === 'render' || style === 'brick') return red > blue * 1.45 && red > green * 1.2 ? 'brick' : 'render'
  const isPainted = luminance(wall) > 185
  if (style === 'granite' && isPainted) return floors > 2 ? 'render' : 'house'
  return style
}

/** Facades are photographed against the sky, which leaves them darker and bluer than they are. */
function correctExposure(color: Color, style: BuildingStyle): Color {
  const [red, green, blue] = color
  const light = luminance(color) * 0.6 + 74
  if (style === 'granite') return mix(withLuminance(GRANITE, light), withLuminance(color, light), 0.12)
  // Violet and pink walls are plain ones in the shade.
  const isTinted = blue > red * 0.96 || (red > green && blue > green)
  return isTinted ? mix(withLuminance(PLASTER, light), withLuminance(color, light), 0.2) : withLuminance(saturate(color, 0.8), light)
}
