import { join } from 'node:path'
import sharp from 'sharp'
import { Graffiti } from './graffiti.ts'

type Spot = [x: number, y: number]
type Quad = [Spot, Spot, Spot, Spot]

const BLACK = '#131316'
const WHITE = '#f6efe9'
const CHERRY = '#e0344c'
const LEAF = '#7ed0a8'

const bar = (left: number, low: number, right: number, high: number): Quad => [[left, low], [right, low], [right, high], [left, high]]
/** Block letters on a grid one unit wide and two high. */
const LETTERS: Record<string, Quad[]> = {
  C: [bar(0, 0, 0.36, 2), bar(0, 0, 1, 0.4), bar(0, 1.6, 1, 2)],
  H: [bar(0, 0, 0.36, 2), bar(0.66, 0, 1.02, 2), bar(0, 0.82, 1, 1.2)],
  E: [bar(0, 0, 0.36, 2), bar(0, 0, 0.95, 0.4), bar(0, 0.82, 0.85, 1.2), bar(0, 1.6, 0.98, 2)],
  R: [bar(0, 0, 0.36, 2), bar(0, 1.62, 0.9, 2), bar(0, 0.74, 0.9, 1.1), bar(0.66, 0.74, 1.02, 1.95), [[0.5, 0.8], [0.8, 0], [1.18, 0], [0.88, 0.8]]],
  Y: [bar(0.34, 0, 0.72, 0.95), [[0.34, 0.95], [0.72, 0.75], [0.36, 2], [-0.04, 2]], [[0.34, 0.75], [0.72, 0.95], [1.1, 2], [0.7, 2]]],
}
const FLAMES: Spot[] = [[0, 1.95], [0.02, 2.2], [0.14, 2.12], [0.2, 2.5], [0.32, 2.2], [0.44, 2.36], [0.52, 2.72], [0.64, 2.3], [0.76, 2.42], [0.88, 2.62], [0.94, 2.25], [1.02, 1.95]]

/** The name in leaning letters whose tops burn, with the colours in turn. */
function burningName(g: Graffiti, text: string, x: number, y: number, unit: number): string {
  return [...text].map((letter, i) => {
    const look = `fill="${i % 2 ? CHERRY : WHITE}"`
    const place = ([u, v]: Spot): Spot => [x + (i * 1.22 + u + v * 0.24) * unit, y + (i * 0.07 + v) * unit]
    // Only the two posts of an H burn, or it would look like an A.
    const flames = letter === 'H' ? [0, 0.66].map((left) => FLAMES.map(([u, v]): Spot => [left + u * 0.36, v])) : [FLAMES]
    return [...LETTERS[letter], ...flames].map((points) => g.shape(points.map(place), look)).join('')
  }).join('')
}

/** Two cherries with faces on one stalk. */
function cherries(g: Graffiti, x: number, y: number, size: number): string {
  const at = (u: number, v: number): Spot => [x + u * size, y + v * size]
  const edge = `stroke="${WHITE}" stroke-width="${g.size(size * 0.035)}"`
  const fruit = (u: number, v: number, isHappy: boolean) => {
    const eye = (side: number) => `<ellipse cx="${g.px(at(u + side, v + 0.06)[0])}" cy="${g.py(at(u, v + 0.06)[1])}" rx="${g.size(size * 0.05)}" ry="${g.size(size * 0.085)}" fill="${WHITE}"/><circle cx="${g.px(at(u + side + 0.015, 0)[0])}" cy="${g.py(at(0, v + 0.04)[1])}" r="${g.size(size * 0.032)}" fill="${BLACK}"/>`
    const mouth = isHappy
      ? g.blob([at(u - 0.13, v - 0.08), at(u, v - 0.1), at(u + 0.13, v - 0.08), at(u + 0.06, v - 0.2), at(u - 0.06, v - 0.2)], `fill="${BLACK}"`)
      : g.line([at(u - 0.11, v - 0.13), at(u, v - 0.1), at(u + 0.11, v - 0.15)], BLACK, size * 0.035)
    return `<circle cx="${g.px(at(u, 0)[0])}" cy="${g.py(at(0, v)[1])}" r="${g.size(size * 0.31)}" fill="${CHERRY}" ${edge}/>${g.line([at(u - 0.2, v + 0.08), at(u - 0.12, v + 0.2)], WHITE, size * 0.04)}${eye(-0.1)}${eye(0.1)}${mouth}`
  }
  return [
    g.line([at(-0.32, -0.02), at(-0.14, 0.45), at(0.18, 0.8)], LEAF, size * 0.05), g.line([at(0.36, -0.12), at(0.34, 0.4), at(0.18, 0.8)], LEAF, size * 0.05),
    g.blob([at(0.18, 0.8), at(0.42, 0.96), at(0.78, 0.82), at(0.5, 0.68)], `fill="${LEAF}"`), g.line([at(0.2, 0.8), at(0.72, 0.82)], BLACK, size * 0.02),
    fruit(-0.34, -0.22, true), fruit(0.36, -0.32, false),
  ].join('')
}

/** A slice of pizza that drips. */
function pizza(g: Graffiti, x: number, y: number, size: number): string {
  const at = (u: number, v: number): Spot => [x + u * size, y + v * size]
  const topping = ([u, v]: Spot) => `<circle cx="${g.px(at(u, 0)[0])}" cy="${g.py(at(0, v)[1])}" r="${g.size(size * 0.075)}" fill="${CHERRY}"/>`
  return g.blob([at(-0.45, 0.35), at(0, 0.5), at(0.45, 0.35), at(0.42, 0.22), at(-0.42, 0.22)], `fill="${CHERRY}"`) +
    g.shape([at(-0.4, 0.24), at(0.4, 0.24), at(0.12, -0.34), at(0.1, -0.52), at(0.04, -0.4), at(0, -0.5), at(-0.05, -0.3), at(-0.2, -0.12), at(-0.22, -0.26), at(-0.26, -0.06)], `fill="${WHITE}"`) +
    ([[-0.17, 0.1], [0.14, 0.12], [0.02, -0.12]] as Spot[]).map(topping).join('')
}

/** A burger with legs on a skateboard. */
function skater(g: Graffiti, x: number, y: number, size: number): string {
  const at = (u: number, v: number): Spot => [x + u * size, y + v * size]
  const wheel = (u: number) => `<circle cx="${g.px(at(u, 0)[0])}" cy="${g.py(at(0, -0.62)[1])}" r="${g.size(size * 0.06)}" fill="${WHITE}"/>`
  const eye = (u: number) => `<ellipse cx="${g.px(at(u, 0)[0])}" cy="${g.py(at(0, 0.36)[1])}" rx="${g.size(size * 0.05)}" ry="${g.size(size * 0.09)}" fill="${BLACK}"/>`
  return [
    g.line([at(-0.16, -0.05), at(-0.24, -0.3), at(-0.16, -0.48)], WHITE, size * 0.07), g.line([at(0.16, -0.05), at(0.28, -0.28), at(0.18, -0.48)], WHITE, size * 0.07),
    g.line([at(-0.58, -0.44), at(-0.42, -0.54), at(0.42, -0.54), at(0.58, -0.44)], CHERRY, size * 0.08), wheel(-0.32), wheel(0.32),
    g.line([at(-0.42, 0.16), at(-0.66, 0.02), at(-0.7, 0.2)], WHITE, size * 0.055), g.line([at(0.42, 0.16), at(0.66, 0.3), at(0.76, 0.16)], WHITE, size * 0.055),
    g.blob([at(-0.42, -0.06), at(0.42, -0.06), at(0.38, 0.06), at(-0.38, 0.06)], `fill="${WHITE}"`), g.line([at(-0.42, 0.11), at(0.42, 0.11)], CHERRY, size * 0.09),
    g.line([at(-0.45, 0.19), at(-0.22, 0.15), at(0, 0.2), at(0.22, 0.15), at(0.45, 0.19)], LEAF, size * 0.06),
    g.blob([at(-0.45, 0.24), at(-0.34, 0.5), at(0, 0.6), at(0.34, 0.5), at(0.45, 0.24)], `fill="${WHITE}"`), eye(-0.12), eye(0.12), g.line([at(-0.08, 0.27), at(0, 0.245), at(0.08, 0.27)], BLACK, size * 0.025),
    ...[-0.1, 0, 0.1].map((v) => g.line([at(-0.95, v - 0.35), at(-0.72, v - 0.35)], CHERRY, size * 0.035)),
  ].join('')
}

/** Lips around a row of metal teeth. */
function lips(g: Graffiti, x: number, y: number, size: number): string {
  const at = (u: number, v: number): Spot => [x + u * size, y + v * size]
  const teeth = Array.from({ length: 5 }, (_, i) => g.shape([at(-0.32 + i * 0.13, -0.1), at(-0.2 + i * 0.13, -0.1), at(-0.2 + i * 0.13, 0.1), at(-0.32 + i * 0.13, 0.1)], `fill="${i % 2 ? WHITE : LEAF}" stroke="${BLACK}" stroke-width="${g.size(size * 0.015)}"`))
  return g.blob([at(-0.58, 0), at(-0.25, 0.32), at(0, 0.22), at(0.25, 0.32), at(0.58, 0), at(0.25, -0.32), at(-0.25, -0.32)], `fill="${CHERRY}"`) +
    g.blob([at(-0.42, 0), at(-0.2, 0.14), at(0.2, 0.14), at(0.42, 0), at(0.2, -0.14), at(-0.2, -0.14)], `fill="${BLACK}"`) + teeth.join('') + g.line([at(-0.3, 0.2), at(-0.16, 0.22)], WHITE, size * 0.04)
}

/** A cat in a diving helmet. */
function spaceCat(g: Graffiti, x: number, y: number, size: number): string {
  const at = (u: number, v: number): Spot => [x + u * size, y + v * size]
  const ring = (r: number, look: string) => `<circle cx="${g.px(x)}" cy="${g.py(y)}" r="${g.size(size * r)}" ${look}/>`
  return [
    g.blob([at(-0.5, -0.42), at(0.5, -0.42), at(0.38, -0.62), at(-0.38, -0.62)], `fill="${CHERRY}"`), ring(0.52, `fill="${WHITE}"`), ring(0.42, `fill="${BLACK}"`),
    g.shape([at(-0.3, 0), at(-0.27, 0.33), at(-0.1, 0.2), at(0.1, 0.2), at(0.27, 0.33), at(0.3, 0), at(0.16, -0.24), at(-0.16, -0.24)], `fill="${CHERRY}"`),
    ...[-0.12, 0.12].map((u) => g.blob([at(u - 0.07, 0.04), at(u, 0.1), at(u + 0.07, 0.04), at(u, -0.02)], `fill="${WHITE}"`)), g.line([at(-0.07, -0.12), at(0, -0.08), at(0.07, -0.12)], WHITE, size * 0.03),
    g.line([at(0.3, 0.42), at(0.46, 0.62)], WHITE, size * 0.05), `<circle cx="${g.px(at(0.48, 0)[0])}" cy="${g.py(at(0, 0.66)[1])}" r="${g.size(size * 0.06)}" fill="${CHERRY}"/>`,
  ].join('')
}

/** A high sneaker without a maker. */
function sneaker(g: Graffiti, x: number, y: number, size: number): string {
  const at = (u: number, v: number): Spot => [x + u * size, y + v * size]
  return g.shape([at(-0.5, -0.24), at(-0.46, 0.42), at(-0.1, 0.5), at(-0.06, 0.18), at(0.32, 0.02), at(0.5, -0.1), at(0.5, -0.24)], `fill="${WHITE}"`) + g.shape([at(-0.47, 0.2), at(-0.46, 0.42), at(-0.1, 0.5), at(-0.08, 0.27)], `fill="${CHERRY}"`) +
    g.line([at(-0.52, -0.29), at(0.52, -0.29)], CHERRY, size * 0.1) + [0, 1, 2].map((i) => g.line([at(-0.08 + i * 0.13, 0.2 - i * 0.07), at(-0.0 + i * 0.13, 0.05 - i * 0.07)], BLACK, size * 0.035)).join('')
}

function brokenHeart(g: Graffiti, x: number, y: number, size: number): string {
  const at = (u: number, v: number): Spot => [x + u * size, y + v * size]
  return g.blob([at(0, 0.25), at(0.28, 0.45), at(0.5, 0.2), at(0.3, -0.15), at(0, -0.5), at(-0.3, -0.15), at(-0.5, 0.2), at(-0.28, 0.45)], `fill="${CHERRY}"`) + g.line([at(0, 0.3), at(-0.08, 0.12), at(0.08, 0), at(-0.05, -0.15), at(0, -0.45)], BLACK, size * 0.08)
}

function star(g: Graffiti, x: number, y: number, size: number, color: string): string {
  return g.shape(Array.from({ length: 8 }, (_, i): Spot => [x + Math.cos((i * Math.PI) / 4) * size * (i % 2 ? 0.28 : 1), y + Math.sin((i * Math.PI) / 4) * size * (i % 2 ? 0.28 : 1)]), `fill="${color}"`)
}

/** The name in katakana, one letter per colour. */
function katakana(g: Graffiti, x: number, y: number, size: number): string {
  const strokes: [number, Spot[]][] = [
    [0, [[0.75, 0.95], [0.2, 0.82]]], [0, [[0, 0.55], [0.95, 0.55]]], [0, [[0.5, 0.86], [0.5, 0.4], [0.2, 0]]], [1.1, [[0.05, 0.55], [0.6, 0.55]]], [1.1, [[0.33, 0.55], [0.33, 0.05]]], [1.1, [[0, 0.05], [0.66, 0.05]]],
    [1.95, [[0.15, 0.9], [0.15, 0.4]]], [1.95, [[0.7, 0.95], [0.7, 0.4], [0.3, 0]]], [2.9, [[0, 0.48], [0.9, 0.48]]],
  ]
  return strokes.map(([shift, points]) => g.line(points.map(([u, v]): Spot => [x + (shift + u) * size, y + v * size]), shift === 1.1 || shift === 2.9 ? CHERRY : WHITE, size * 0.15)).join('')
}

function front(): string {
  const [width, height] = [3.65, 5.25]
  const g = new Graffiti(height, 260)
  const art = [
    burningName(g, 'CHERRY', 0.16, 3.75, 0.315),
    g.boombox(0.16, 2.9, 0.78, 0, [WHITE, CHERRY]), spaceCat(g, 1.38, 2.95, 0.5), cherries(g, 0.55, 2.28, 0.72), star(g, 1.06, 2.62, 0.07, WHITE), star(g, 1.64, 3.34, 0.06, CHERRY), star(g, 0.1, 2.75, 0.05, WHITE),
    lips(g, 1.35, 2.22, 0.56), pizza(g, 1.44, 1.66, 0.44), skater(g, 0.6, 1.42, 0.62), brokenHeart(g, 1.12, 1.16, 0.2), g.cassette(1.28, 0.98, 0.38, -8, [WHITE, CHERRY]), star(g, 0.12, 1.72, 0.06, CHERRY), star(g, 1.06, 1.86, 0.05, WHITE),
    katakana(g, 0.1, 0.5, 0.25), sneaker(g, 1.4, 0.62, 0.52),
  ]
  return svg(g, width, height, art.join(''))
}

/** The wall at the end of the room, over the decks. */
function back(): string {
  const [width, height] = [5.1, 3.6]
  const g = new Graffiti(height, 170)
  const sparks = Array.from({ length: 26 }, (_, i) => star(g, 0.2 + ((i * 1.93) % 4.7), 0.3 + ((i * 1.27) % 3.1), 0.03 + (i % 4) * 0.018, i % 3 ? WHITE : CHERRY))
  const art = [...sparks, cherries(g, 2.45, 2.28, 1.3), lips(g, 0.75, 2.5, 0.8), pizza(g, 4.35, 2.6, 0.8), burningName(g, 'CHERRY', 0.75, 0.25, 0.42)]
  return svg(g, width, height, art.join(''))
}

function svg(g: Graffiti, width: number, height: number, art: string): string {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.round(width * g.pixels)}" height="${Math.round(height * g.pixels)}"><rect width="100%" height="100%" fill="${BLACK}"/>${art}</svg>`
}

const save = (picture: string, name: string) => sharp(Buffer.from(picture)).webp({ quality: 86 }).toFile(join(import.meta.dirname, name))
await Promise.all([save(front(), 'cherry-club.webp'), save(back(), 'cherry-club-inside.webp')])
