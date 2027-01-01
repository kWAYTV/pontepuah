import { join } from 'node:path'
import sharp from 'sharp'
import { featherAt, type Feather, strokesOf } from './feathers.ts'
import { randomFrom } from './random.ts'

/** Metres. The mural covers the whole front of the bar, and its points count from the lower left corner. */
const WIDTH = 6.6
const HEIGHT = 4.3
const PIXELS = 310
const SHUTTER = { left: 2.56, right: 5.36, bottom: 0.91, top: 2.72 }
const PANEL = 5.5
const EYES = [{ x: 3.45, side: -1 }, { x: 4.4, side: 1 }]
const EYE_HEIGHT = 1.68

const random = randomFrom(16)
const between = (low: number, high: number) => low + (high - low) * random()
const px = (x: number) => (x * PIXELS).toFixed(1)
const py = (y: number) => ((HEIGHT - y) * PIXELS).toFixed(1)
const at = (x: number, y: number) => `${px(x)} ${py(y)}`
const path = (points: [number, number][]) => points.map(([x, y], i) => `${i ? 'L' : 'M'}${at(x, y)}`).join('')

function sky(): string {
  const puffs = [[1.75, 2.0], [2.2, 1.75], [1.65, 1.35], [2.15, 1.1], [1.9, 2.95], [2.3, 3.4], [1.2, 3.4], [3.2, 3.5], [4.4, 3.55], [5.5, 3.3], [6.1, 2.7], [4.4, 0.6], [3.3, 0.55], [5.7, 2.4], [0.9, 3.75], [2.1, 0.55]]
  const clouds = puffs.flatMap(([x, y]) =>
    Array.from({ length: 30 }, () => {
      const [dx, dy, size] = [between(-0.45, 0.45), between(-0.14, 0.18), between(0.03, 0.14)]
      const cloud = `<ellipse cx="${px(x + dx)}" cy="${py(y + dy)}" rx="${size * PIXELS * 1.3}" ry="${size * PIXELS * 0.8}" fill="#2a7bcb" opacity=".2"/>`
      const shade = `<ellipse cx="${px(x + dx)}" cy="${py(y + dy - size * 0.6)}" rx="${size * PIXELS * 1.4}" ry="${size * PIXELS * 0.7}" fill="#071230" opacity=".22"/>`
      return cloud + shade
    }),
  )
  const stars = Array.from({ length: 95 }, () => {
    const size = random() ** 4 * 4.2 + 1.2
    return `<circle cx="${px(between(0, WIDTH))}" cy="${py(between(0.1, HEIGHT))}" r="${size}" fill="#d9ecff" opacity="${between(0.5, 1)}"/>`
  })
  return `<rect width="100%" height="100%" fill="url(#night)"/><g filter="url(#cloudy)">${clouds.join('')}</g>${stars.join('')}`
}

function flyingOwl(): string {
  const [x, y] = [2.04, 3.32]
  const wings = [-1, 1].map((side) => {
    // Long feathers open like a fan from the arm of the wing.
    const quills = Array.from({ length: 13 }, (_, i) => {
      const along = i / 12
      const [rootX, rootY] = [0.1 + along * 0.27, 0.03 + along * 0.17]
      const [tipX, tipY] = [0.16 + along * 0.47, -0.1 + along ** 1.3 * 0.37]
      const line = `M${at(x + side * rootX, y + rootY)}Q${at(x + side * (rootX + tipX) * 0.55, y + (rootY + tipY) / 2 + 0.03)} ${at(x + side * tipX, y + tipY)}`
      return `<path d="${line}" stroke="#4fb0f5" stroke-width="17" stroke-linecap="round" fill="none"/><path d="${line}" stroke="#123f7d" stroke-width="11" stroke-linecap="round" fill="none"/>`
    })
    return `${quills.join('')}<path d="M${at(x + side * 0.06, y + 0.02)}Q${at(x + side * 0.24, y + 0.2)} ${at(x + side * 0.6, y + 0.28)}" stroke="#7fcdfb" stroke-width="10" stroke-linecap="round" fill="none"/>`
  })
  const eyes = [-1, 1].map((side) => `<ellipse cx="${px(x + side * 0.045)}" cy="${py(y + 0.02)}" rx="9" ry="7" fill="#d6efff"/><circle cx="${px(x + side * 0.04)}" cy="${py(y + 0.02)}" r="4" fill="#061026"/>`)
  return `${wings.join('')}<ellipse cx="${px(x)}" cy="${py(y - 0.01)}" rx="38" ry="31" fill="#2f86cf"/><path d="M${at(x - 0.11, y + 0.09)}L${at(x, y + 0.03)}L${at(x + 0.11, y + 0.09)}" stroke="#8fd3ff" stroke-width="6" fill="none"/>${eyes.join('')}
    <path d="M${at(x - 0.02, y - 0.02)}L${at(x + 0.02, y - 0.02)}L${at(x, y - 0.07)}Z" fill="#061026"/><path d="M${at(x - 0.1, y - 0.1)}L${at(x - 0.04, y - 0.19)}L${at(x, y - 0.11)}L${at(x + 0.05, y - 0.19)}L${at(x + 0.1, y - 0.1)}Z" fill="#1c5ca3"/>`
}

/** Two orange eyes that look out of the dark, and little else of the owl. */
function staringOwl(): string {
  const middle = (EYES[0].x + EYES[1].x) / 2
  const feathers: Feather[] = []
  for (const { x, side } of EYES) {
    for (let i = 0; i < 620; i++) {
      const angle = between(0, Math.PI * 2)
      const distance = 0.27 + random() ** 1.4 * 0.62
      const [fx, fy] = [x + Math.cos(angle) * distance * 1.05 + side * 0.1, EYE_HEIGHT + Math.sin(angle) * distance * 0.95]
      if ((fx - middle) * side < 0.05) continue
      const light = distance > 0.7 ? 0.62 : distance > 0.45 ? 0.32 : 0.5
      feathers.push({ x: fx, y: fy, angle: angle + side * 0.25, length: between(0.08, 0.2), light: light * between(0.45, 1.1) })
    }
    // The brows climb from the beak to the tufts over the ears.
    for (let i = 0; i < 460; i++) {
      const along = random()
      const reach = (between(-0.16, 0.16) + between(-0.1, 0.12)) * (0.6 + along * 1.5)
      feathers.push({ x: middle + side * (0.06 + along * 1.15), y: EYE_HEIGHT + 0.1 + along ** 1.25 * 0.92 + reach, angle: side > 0 ? 0.72 : Math.PI - 0.72, length: between(0.1, 0.24), light: between(0.12, 0.8) * (1 - along * 0.35) })
    }
  }
  for (let i = 0; i < 260; i++) {
    feathers.push({ x: middle + between(-0.17, 0.17), y: EYE_HEIGHT + between(0.12, 0.85), angle: Math.PI / 2 + between(-0.3, 0.3), length: between(0.08, 0.17), light: between(0.15, 0.6) })
    feathers.push({ x: middle + between(-0.85, 0.85), y: between(0.95, 1.28), angle: -Math.PI / 2 + between(-0.35, 0.35), length: between(0.1, 0.2), light: between(0.1, 0.42) })
  }
  const eyes = EYES.map(({ x, side }, i) => {
    const point = (dx: number, dy: number) => at(x + side * dx, EYE_HEIGHT + dy)
    const shape = `M${point(-0.25, -0.0)}Q${point(0, 0.08)} ${point(0.25, 0.17)}Q${point(0.29, -0.08)} ${point(0.08, -0.17)}Q${point(-0.15, -0.19)} ${point(-0.25, 0)}Z`
    return `<path d="${shape}" fill="#050a18" stroke="#050a18" stroke-width="30" stroke-linejoin="round"/><clipPath id="eye${i}"><path d="${shape}"/></clipPath>
      <g clip-path="url(#eye${i})"><circle cx="${px(x)}" cy="${py(EYE_HEIGHT)}" r="${0.29 * PIXELS}" fill="url(#iris)"/>
      <circle cx="${px(x - side * 0.01)}" cy="${py(EYE_HEIGHT + 0.03)}" r="${0.1 * PIXELS}" fill="#080608"/>
      <ellipse cx="${px(x + 0.05)}" cy="${py(EYE_HEIGHT + 0.065)}" rx="10" ry="8" fill="#fffbe8"/></g>
      <path d="M${point(-0.31, 0.0)}Q${point(0, 0.1)} ${point(0.33, 0.22)}" stroke="#04070f" stroke-width="22" fill="none" stroke-linecap="round"/>`
  })
  const beak = `<path d="M${at(middle - 0.05, 1.52)}Q${at(middle + 0.02, 1.62)} ${at(middle + 0.09, 1.5)}Q${at(middle + 0.11, 1.25)} ${at(middle + 0.06, 1.05)}Q${at(middle - 0.04, 1.2)} ${at(middle - 0.05, 1.52)}Z" fill="#12376f"/>
    <path d="M${at(middle - 0.02, 1.49)}Q${at(middle - 0.0, 1.25)} ${at(middle + 0.055, 1.09)}Q${at(middle + 0.06, 1.3)} ${at(middle + 0.025, 1.5)}Z" fill="#b9e4ff"/>`
  return `<g clip-path="url(#shutter)"><rect width="100%" height="100%" fill="#050c1f" opacity=".55"/><g filter="url(#soft)" opacity=".5"><ellipse cx="${px(middle)}" cy="${py(1.75)}" rx="${1.05 * PIXELS}" ry="${0.72 * PIXELS}" fill="#0f3f80"/></g>${strokesOf(feathers, px, py, 4.5)}${eyes.join('')}${beak}</g>`
}

/** The owl that watches the street from the panel on the right. */
function watchingOwl(): string {
  const body: [number, number][] = [[5.5, 0], [5.56, 0.4], [5.66, 0.75], [5.76, 1.0], [6.0, 1.15], [6.35, 1.2], [6.6, 1.1], [6.6, 0]]
  const head: [number, number][] = [[5.68, 1.2], [5.72, 1.5], [5.66, 1.72], [5.72, 2.0], [5.92, 2.12], [6.12, 2.05], [6.34, 2.16], [6.55, 2.24], [6.58, 1.9], [6.6, 1.5], [6.52, 1.05], [6.2, 0.8], [5.88, 0.95]]
  const inside = (ring: [number, number][], x: number, y: number) =>
    ring.reduce((is, [ax, ay], i) => {
      const [bx, by] = ring[(i + 1) % ring.length]
      return ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax ? !is : is
    }, false)
  const fill = (ring: [number, number][], count: number, feather: (x: number, y: number) => Partial<Feather>) => {
    const feathers: Feather[] = []
    while (feathers.length < count) {
      const [x, y] = [between(PANEL, WIDTH), between(0, 2.3)]
      if (inside(ring, x, y)) feathers.push({ x, y, angle: -Math.PI / 2, length: 0.12, light: between(0.4, 1), ...feather(x, y) })
    }
    return feathers.sort((a, b) => a.y - b.y)
  }
  const eye = [6.1, 1.74]
  const plumage = fill(body, 900, (x) => ({ angle: -Math.PI / 2 + (x - 6.1) * 0.7 + between(-0.12, 0.12), length: between(0.1, 0.2), light: between(0.3, 0.85) }))
  const face = fill(head, 1000, (x, y) => {
    const angle = Math.atan2(y - eye[1], x - eye[0])
    return { angle: angle + between(-0.25, 0.25), length: between(0.07, 0.16), light: between(0.35, 1) }
  })
  const chest: Feather[] = Array.from({ length: 760 }, () => {
    const along = random()
    const spread = 0.1 + 0.17 * Math.sin(Math.PI * along)
    return { x: 6.02 + along * 0.26 + between(-spread, spread), y: 1.22 - along * 0.8, angle: -Math.PI / 2 + between(-0.25, 0.35), length: between(0.09, 0.2), light: between(1.15, 1.6) }
  })
  const bib: Feather[] = Array.from({ length: 420 }, () => featherAt([5.88 + between(-0.03, 0.27), 1.2 + between(0, 0.36)], -Math.PI / 2 + between(-0.5, 0.3), between(0.07, 0.16), between(1.1, 1.6)))
  return `<g clip-path="url(#panel)"><path d="${path(body)}Z" fill="#114a8c"/>${strokesOf(plumage, px, py, 6)}${strokesOf(chest, px, py, 5)}
    <path d="${path(head)}Z" fill="#0f3f7c"/>${strokesOf(face, px, py, 5)}${strokesOf(bib, px, py, 4.5)}
    <path d="M${at(5.86, 1.86)}Q${at(5.7, 1.68)} ${at(5.78, 1.36)}Q${at(5.82, 1.22)} ${at(5.86, 1.32)}Q${at(5.98, 1.52)} ${at(5.96, 1.76)}Z" fill="#0a2350" stroke="#8ccdfb" stroke-width="4"/>
    <path d="M${at(5.83, 1.76)}Q${at(5.76, 1.6)} ${at(5.81, 1.42)}" stroke="#59aef0" stroke-width="9" fill="none" stroke-linecap="round"/>
    <path d="M${at(5.98, 1.74)}Q${at(6.1, 1.85)} ${at(6.27, 1.8)}Q${at(6.23, 1.63)} ${at(6.1, 1.63)}Q${at(6.0, 1.65)} ${at(5.98, 1.74)}Z" fill="#f2e6b8" stroke="#050a18" stroke-width="14"/>
    <circle cx="${px(6.12)}" cy="${py(1.74)}" r="17" fill="#080608"/><circle cx="${px(6.14)}" cy="${py(1.765)}" r="5" fill="#fff"/>
    <path d="M${at(5.92, 1.8)}Q${at(6.1, 1.9)} ${at(6.4, 2.02)}" stroke="#050a18" stroke-width="20" fill="none" stroke-linecap="round"/>
    <path d="M${at(5.94, 1.86)}Q${at(6.14, 1.97)} ${at(6.5, 2.17)}" stroke="#7cc6fa" stroke-width="9" fill="none" stroke-linecap="round"/></g>`
}

function shutterSlats(): string {
  const { left, right, bottom, top } = SHUTTER
  const slats = []
  for (let y = bottom; y < top; y += 0.078) {
    slats.push(`<rect x="${px(left)}" y="${py(y + 0.022)}" width="${(right - left) * PIXELS}" height="7" fill="#02050d" opacity=".8"/>`)
    slats.push(`<rect x="${px(left)}" y="${py(y + 0.074)}" width="${(right - left) * PIXELS}" height="4" fill="#9fd0ff" opacity=".13"/>`)
  }
  return slats.join('')
}

const picture = `<svg xmlns="http://www.w3.org/2000/svg" width="${WIDTH * PIXELS}" height="${HEIGHT * PIXELS}">
  <defs>
    <linearGradient id="night" x2="0" y2="1"><stop offset="0" stop-color="#070c1c"/><stop offset=".45" stop-color="#0b1c42"/><stop offset="1" stop-color="#0a1530"/></linearGradient>
    <radialGradient id="iris"><stop offset="0" stop-color="#c78a2e"/><stop offset=".55" stop-color="#b9630f"/><stop offset="1" stop-color="#8a2c08"/></radialGradient>
    <filter id="cloudy" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="4" seed="4"/><feDisplacementMap in="SourceGraphic" scale="75" xChannelSelector="R" yChannelSelector="G"/><feGaussianBlur stdDeviation="5"/></filter>
    <filter id="soft"><feGaussianBlur stdDeviation="11"/></filter>
    <clipPath id="shutter"><rect x="${px(SHUTTER.left)}" y="${py(SHUTTER.top)}" width="${(SHUTTER.right - SHUTTER.left) * PIXELS}" height="${(SHUTTER.top - SHUTTER.bottom) * PIXELS}"/></clipPath>
    <clipPath id="panel"><rect x="${px(PANEL)}" y="0" width="${(WIDTH - PANEL) * PIXELS}" height="100%"/></clipPath>
  </defs>${sky()}${flyingOwl()}${staringOwl()}${shutterSlats()}${watchingOwl()}</svg>`

// It hangs in the shade of the balcony, where the game darkens it once more.
await sharp(Buffer.from(picture)).modulate({ brightness: 1.4, saturation: 1.2 }).webp({ quality: 86 }).toFile(join(import.meta.dirname, 'buho-azul.webp'))
