import { existsSync } from 'node:fs'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import sharp from 'sharp'
import { type Color, luminance, typicalColor } from '../geography/color.ts'
import { mapInParallel } from './parallel.ts'

const SERVICE =
  'https://ovc.catastro.meh.es/OVCServWeb/OVCWcfLibres/OVCFotoFachada.svc/RecuperarFotoFachadaGet?ReferenciaCatastral='
const CACHE = join(import.meta.dirname, '../../.cache')
const FILE = join(CACHE, 'facade-colors.json')
const PARALLEL_DOWNLOADS = 4
const SAVE_EVERY = 100
const MOST_FAILURES = 25
const SAMPLES_PER_SIDE = 60

/** `null` means the Cadastre has no usable photo. */
export type FacadeColors = Record<string, Color | null>

/** The colors measured so far. Buildings without one get a color typical of their age and use. */
export async function readFacadeColors(): Promise<FacadeColors> {
  return existsSync(FILE) ? JSON.parse(await readFile(FILE, 'utf8')) : {}
}

/**
 * Measures wall colors in the Cadastre's facade photos.
 * The photos show people and cars, so they are never kept: only one color per building is.
 */
export async function measureFacadeColors(references: string[]): Promise<void> {
  const colors = await readFacadeColors()
  const missing = references.filter((reference) => !(reference in colors))
  let done = 0
  let failures = 0
  const save = () => writeFile(FILE, JSON.stringify(colors))
  await mkdir(CACHE, { recursive: true })
  await mapInParallel(missing, PARALLEL_DOWNLOADS, async (reference) => {
    if (failures > MOST_FAILURES) return
    try {
      const response = await fetch(SERVICE + reference, { signal: AbortSignal.timeout(30_000) })
      if (!response.ok) throw new Error(`The Cadastre answered ${response.status}`)
      colors[reference] = await wallColorIn(Buffer.from(await response.arrayBuffer()))
      failures = 0
    } catch (error) {
      failures++
      console.warn(reference, (error as Error).message)
    }
    if (++done % SAVE_EVERY === 0) {
      await save()
      console.log(`${done} of ${missing.length}`)
    }
  })
  await save()
  if (failures > MOST_FAILURES) throw new Error('The Cadastre stopped answering. Run this again later to continue.')
}

/** Photos are framed on the building, so its wall fills the middle. */
async function wallColorIn(file: Buffer): Promise<Color | null> {
  if (file.length < 1000) return null
  const { width, height } = await sharp(file, { failOn: 'none' }).metadata()
  const middle = {
    left: Math.floor(width * 0.28),
    top: Math.floor(height * 0.28),
    width: Math.floor(width * 0.44),
    height: Math.floor(height * 0.36),
  }
  const data = await sharp(file, { failOn: 'none' })
    .extract(middle)
    .resize(SAMPLES_PER_SIDE, SAMPLES_PER_SIDE, { fit: 'fill', kernel: 'nearest' })
    .toColorspace('srgb')
    .removeAlpha()
    .raw()
    .toBuffer()
  const colors: Color[] = []
  for (let i = 0; i < data.length; i += 3) {
    const color: Color = [data[i], data[i + 1], data[i + 2]]
    if (!isSky(color) && !isLeaf(color)) colors.push(color)
  }
  if (colors.length < SAMPLES_PER_SIDE ** 2 * 0.35) return null
  return (typicalColor(colors, 0.45, 0.85)?.map(Math.round) as Color | undefined) ?? null
}

function isSky(color: Color): boolean {
  return luminance(color) > 238 || (color[2] > 150 && color[2] > color[0] * 1.22)
}

function isLeaf([red, green, blue]: Color): boolean {
  return green > red * 1.12 && green > blue * 1.15
}
