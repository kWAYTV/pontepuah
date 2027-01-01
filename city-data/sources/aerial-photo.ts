import sharp from 'sharp'
import type { Color } from '../geography/color.ts'
import type { Point } from '../geography/projection.ts'
import { download } from './download.ts'
import { findOnSheet, MAP_SHEETS } from './map-sheets.ts'
import { mapInParallel } from './parallel.ts'

const SERVICE = 'https://www.ign.es/wms-inspire/pnoa-ma'
const PIXELS = 2000
const PARALLEL_DOWNLOADS = 5
/** The darkest and lightest things in the photo, which the haze turns blue and pale. */
const BLACK: Color = [26, 42, 62]
const WHITE: Color = [225, 223, 222]

export type PhotoLookup = (point: Point) => Color | undefined

/** IGN's latest aerial photo of the city, with pixels of half a metre. */
export async function readAerialPhoto(): Promise<PhotoLookup> {
  const photos = await mapInParallel(MAP_SHEETS, PARALLEL_DOWNLOADS, async ({ name, west, south, east, north }) => {
    const url =
      `${SERVICE}?service=WMS&version=1.3.0&request=GetMap&layers=OI.OrthoimageCoverage&styles=&crs=EPSG:25829` +
      `&bbox=${[west, south, east, north].map((value) => value.toFixed(2))}&width=${PIXELS}&height=${PIXELS}&format=image/jpeg`
    return sharp(await download(`aerial-photo/${name}.jpg`, url)).removeAlpha().raw().toBuffer()
  })
  return (point) => {
    const place = findOnSheet(point)
    if (!place) return undefined
    const data = photos[place.sheet]
    const index = (Math.floor(place.down * PIXELS) * PIXELS + Math.floor(place.across * PIXELS)) * 3
    return removeHaze([data[index], data[index + 1], data[index + 2]])
  }
}

function removeHaze(color: Color): Color {
  return color.map((value, i) => Math.min(Math.max((value - BLACK[i]) / (WHITE[i] - BLACK[i]), 0), 1) * 255) as Color
}
