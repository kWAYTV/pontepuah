/** Letters as the strokes of a thick brush, on a grid where small letters are one unit high. */
type Stroke = [x: number, y: number][]

const ROUND: Stroke = Array.from({ length: 13 }, (_, i) => [0.45 + 0.4 * Math.cos((i * Math.PI) / 6 + 1.2), 0.5 + 0.48 * Math.sin((i * Math.PI) / 6 + 1.2)])

const LETTERS: Record<string, { width: number; strokes: Stroke[] }> = {
  G: { width: 1.25, strokes: [[[1.02, 0.92], [0.62, 1.12], [0.18, 0.85], [0.08, 0.38], [0.36, 0.02], [0.78, 0.18], [1.04, 0.7]], [[1.12, 1.15], [1.04, 0.2], [0.9, -0.55], [0.45, -0.85], [0.02, -0.55]]] },
  r: { width: 0.72, strokes: [[[0.02, 1.02], [0.12, 0.5], [0.08, 0]], [[0.1, 0.55], [0.32, 0.95], [0.66, 0.9]]] },
  o: { width: 0.95, strokes: [ROUND] },
  v: { width: 0.9, strokes: [[[0, 1.02], [0.32, 0.03], [0.55, 0.55], [0.86, 1.2]]] },
  e: { width: 0.95, strokes: [[[0.12, 0.48], [0.68, 0.6], [0.66, 0.95], [0.32, 1.0], [0.06, 0.6], [0.16, 0.12], [0.5, 0], [0.92, 0.28]]] },
  H: { width: 1.05, strokes: [[[0.02, 1.7], [0.1, 0]], [[0.86, 1.75], [0.8, 0]], [[0.04, 0.85], [0.84, 0.92]]] },
  u: { width: 0.95, strokes: [[[0, 1], [0.06, 0.28], [0.34, 0], [0.68, 0.3], [0.76, 1]], [[0.76, 1], [0.84, 0]]] },
  s: { width: 0.8, strokes: [[[0.66, 0.85], [0.34, 1.0], [0.1, 0.75], [0.58, 0.36], [0.42, 0], [0.02, 0.12]]] },
  t: { width: 0.65, strokes: [[[0.28, 1.6], [0.26, 0.2], [0.5, 0]], [[0, 1.05], [0.6, 1.08]]] },
  h: { width: 0.8, strokes: [[[0, 1.7], [0.04, 0]], [[0.04, 0.6], [0.34, 1], [0.6, 0.7], [0.62, 0]]] },
}

interface Lettering {
  x: number
  y: number
  /** Height of a small letter. */
  size: number
  /** How much each letter rises above the one before. */
  climb?: number
  lean?: number
}

/** The line that a brush follows to write a word, for the `d` of a path. `px` and `py` turn metres into pixels. */
export function brushed(word: string, { x, y, size, climb = 0, lean = 0.18 }: Lettering, px: (x: number) => string, py: (y: number) => string): string {
  let along = 0
  return [...word]
    .map((letter) => {
      const { width, strokes } = LETTERS[letter]
      const place = ([u, v]: [number, number]): [number, number] => [x + (along + u + v * lean) * size, y + (v + (along + u) * climb) * size]
      const lines = strokes.map((stroke) => curveThrough(stroke.map(place), px, py)).join('')
      along += width
      return lines
    })
    .join('')
}

/** A smooth curve through all the points. */
export function curveThrough(points: [number, number][], px: (x: number) => string, py: (y: number) => string): string {
  const at = ([x, y]: [number, number]) => `${px(x)} ${py(y)}`
  const near = (i: number) => points[Math.min(Math.max(i, 0), points.length - 1)]
  const bend = (from: [number, number], a: [number, number], b: [number, number]): [number, number] => [from[0] + (b[0] - a[0]) / 6, from[1] + (b[1] - a[1]) / 6]
  return points.slice(1).reduce((path, point, i) => {
    return `${path}C${at(bend(points[i], near(i - 1), point))} ${at(bend(point, near(i + 2), points[i]))} ${at(point)}`
  }, `M${at(points[0])}`)
}
