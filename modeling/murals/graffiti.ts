import { brushed, curveThrough } from './brush-letters.ts'

type Spot = [x: number, y: number]

/** What the walls of The Groove House are painted with. Points are metres from the lower left corner. */
export class Graffiti {
  readonly pixels: number
  private readonly height: number

  constructor(height: number, pixels: number) {
    this.height = height
    this.pixels = pixels
  }

  px = (x: number) => (x * this.pixels).toFixed(1)
  py = (y: number) => ((this.height - y) * this.pixels).toFixed(1)
  at = (x: number, y: number) => `${this.px(x)} ${this.py(y)}`
  size = (metres: number) => (metres * this.pixels).toFixed(1)

  shape(points: Spot[], look: string): string {
    return `<path d="${points.map(([x, y], i) => `${i ? 'L' : 'M'}${this.at(x, y)}`).join('')}Z" ${look}/>`
  }

  blob(points: Spot[], look: string): string {
    return `<path d="${curveThrough([...points, points[0]], this.px, this.py)}Z" ${look}/>`
  }

  line(points: Spot[], color: string, width: number, more = ''): string {
    return `<path d="${curveThrough(points, this.px, this.py)}" stroke="${color}" stroke-width="${this.size(width)}" fill="none" stroke-linecap="round" stroke-linejoin="round" ${more}/>`
  }

  /** The name as it is over the door: white brush strokes with a dark edge and another around it. */
  word(text: string, place: Parameters<typeof brushed>[1], weight: number, [fill, edge, halo]: [string, string, string]): string {
    const path = brushed(text, place, this.px, this.py)
    const pass = (color: string, width: number) => `<path d="${path}" stroke="${color}" stroke-width="${this.size(width)}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`
    return pass(halo, weight * 2.5) + pass(edge, weight * 1.95) + pass(fill, weight)
  }

  /** A record seen at an angle, with its grooves and two fans of light. */
  record(x: number, y: number, wide: number, tall: number, turn: number, [dark, middle, bright]: [string, string, string]): string {
    const [cx, cy] = [this.px(x), this.py(y)]
    const ring = (share: number, look: string) => `<ellipse cx="${cx}" cy="${cy}" rx="${this.size(wide * share)}" ry="${this.size(tall * share)}" ${look}/>`
    const grooves = Array.from({ length: 15 }, (_, i) => ring(0.4 + i * 0.039, `fill="none" stroke="${i % 3 ? dark : bright}" stroke-width="${this.size(0.006)}" opacity="${i % 3 ? 0.75 : 0.5}"`))
    const fan = (angle: number, spread: number, opacity: number) => {
      const edge = (a: number): Spot => [x + Math.cos(a) * wide * 0.96, y + Math.sin(a) * tall * 0.96]
      return this.shape([[x, y], edge(angle - spread), edge(angle - spread * 0.3), edge(angle + spread * 0.3), edge(angle + spread)], `fill="${bright}" opacity="${opacity}"`)
    }
    const fans = [0.5, 0.5 + Math.PI].flatMap((angle) => [fan(angle, 0.42, 0.25), fan(angle, 0.24, 0.35), fan(angle, 0.1, 0.6)])
    const light = [2.1, 2.1 + Math.PI].flatMap((angle) => [fan(angle, 0.2, 0.25), fan(angle, 0.07, 0.4)])
    return `<g transform="rotate(${turn} ${cx} ${cy})">${ring(1.03, `fill="#0b0a0a"`)}${ring(1, `fill="${middle}"`)}${fans.join('')}${light.join('')}${grooves.join('')}
      ${ring(0.34, `fill="#100f10" stroke="${bright}" stroke-width="${this.size(0.01)}"`)}${ring(0.05, `fill="#e9e6df"`)}</g>`
  }

  /** Fingers and thumb as thick lines, each from the knuckles to the tip. */
  hand(wrist: Spot, palm: Spot, tips: Spot[][], width: number, [shade, skin, light]: [string, string, string]): string {
    const fingers = tips.map((joints): Spot[] => [[palm[0] + (joints[0][0] - palm[0]) * 0.3, palm[1] + (joints[0][1] - palm[1]) * 0.3], ...joints])
    const lit = (points: Spot[]): Spot[] => points.map(([x, y]) => [x - width * 0.12, y + width * 0.16])
    const arm: Spot[] = [wrist, palm]
    return [
      this.line(arm, '#120b08', width * 3.2),
      ...fingers.map((finger) => this.line(finger, '#120b08', width * 1.45)),
      this.line(arm, shade, width * 2.7),
      ...fingers.flatMap((finger) => [this.line(finger, shade, width * 1.08), this.line(lit(finger), skin, width * 0.72), this.line(lit(lit(finger)), light, width * 0.24, 'opacity=".75"')]),
      this.line(lit(arm), skin, width * 2),
      this.line(lit(lit(arm)), light, width * 0.7, 'opacity=".4"'),
      ...tips.map((joints) => `<circle cx="${this.px(joints[joints.length - 1][0])}" cy="${this.py(joints[joints.length - 1][1])}" r="${this.size(width * 0.24)}" fill="${light}" opacity=".8"/>`),
    ].join('')
  }

  boombox(x: number, y: number, width: number, turn: number, [edge, body]: [string, string]): string {
    const height = width * 0.56
    const box = (left: number, low: number, right: number, high: number, look: string) =>
      `<rect x="${this.px(x + left * width)}" y="${this.py(y + high * height)}" width="${this.size((right - left) * width)}" height="${this.size((high - low) * height)}" ${look}/>`
    const line = `stroke="${edge}" stroke-width="${this.size(width * 0.016)}"`
    const cone = (at: number) => [0.27, 0.19, 0.08].map((r, i) => `<circle cx="${this.px(x + at * width)}" cy="${this.py(y + 0.36 * height)}" r="${this.size(r * height)}" fill="${i === 1 ? '#232326' : body}" ${line}/>`).join('')
    return `<g transform="rotate(${turn} ${this.px(x)} ${this.py(y)})">${box(0.12, 1, 0.88, 1.28, `fill="none" ${line}`)}${box(0, 0, 1, 1, `fill="${body}" ${line}`)}
      ${box(0.05, 0.76, 0.95, 0.9, `fill="#17171a" ${line}`)}${cone(0.2)}${cone(0.8)}${box(0.37, 0.14, 0.63, 0.62, `fill="#17171a" ${line}`)}${box(0.42, 0.3, 0.58, 0.46, `fill="${body}"`)}</g>`
  }

  cassette(x: number, y: number, width: number, turn: number, [edge, body]: [string, string]): string {
    const height = width * 0.62
    const line = `stroke="${edge}" stroke-width="${this.size(width * 0.03)}"`
    const reel = (at: number) => `<circle cx="${this.px(x + at * width)}" cy="${this.py(y + 0.52 * height)}" r="${this.size(0.1 * width)}" fill="#dad6cc" ${line}/>`
    return `<g transform="rotate(${turn} ${this.px(x)} ${this.py(y)})"><rect x="${this.px(x)}" y="${this.py(y + height)}" width="${this.size(width)}" height="${this.size(height)}" rx="${this.size(width * 0.05)}" fill="${body}" ${line}/>
      <rect x="${this.px(x + width * 0.12)}" y="${this.py(y + height * 0.84)}" width="${this.size(width * 0.76)}" height="${this.size(height * 0.52)}" fill="#8f8c86"/>${reel(0.32)}${reel(0.68)}</g>`
  }

  /** Towers side by side, from `left` to `right`. */
  skyline(left: number, right: number, foot: number, top: number, color: string, random: () => number): string {
    const towers = []
    for (let x = left; x < right; ) {
      const width = 0.07 + random() * 0.14
      const height = (top - foot) * (0.35 + 0.65 * random())
      const roof = random()
      const points: Spot[] = [[x, foot], [x, foot + height], ...(roof > 0.6 ? [[x + width * 0.45, foot + height * 1.03], [x + width * 0.5, foot + height * 1.22], [x + width * 0.55, foot + height * 1.03]] as Spot[] : roof > 0.35 ? [[x + width * 0.5, foot + height * 1.1]] as Spot[] : []), [x + width, foot + height], [x + width, foot]]
      towers.push(this.shape(points, `fill="${color}"`))
      x += width * 0.86
    }
    return towers.join('')
  }
}
