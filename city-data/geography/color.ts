/** Red, green and blue from 0 to 255. */
export type Color = [red: number, green: number, blue: number]

export function luminance([red, green, blue]: Color): number {
  return red * 0.3 + green * 0.59 + blue * 0.11
}

/** The usual color of a surface: the average of its lit pixels, without shadows, vents or glare. */
export function typicalColor(colors: Color[], from = 0.5, to = 0.9): Color | undefined {
  const byLight = colors.toSorted((a, b) => luminance(a) - luminance(b))
  const lit = byLight.slice(Math.floor(byLight.length * from), Math.max(Math.ceil(byLight.length * to), 1))
  if (lit.length === 0) return undefined
  return [0, 1, 2].map((channel) => lit.reduce((sum, color) => sum + color[channel], 0) / lit.length) as Color
}

/** 0 leaves a gray, 1 leaves the color as it is. */
export function saturate(color: Color, amount: number): Color {
  const gray = luminance(color)
  return color.map((value) => gray + (value - gray) * amount) as Color
}

/** The same color with another lightness. */
export function withLuminance(color: Color, target: number): Color {
  const gain = target / Math.max(luminance(color), 1)
  return color.map((value) => value * gain) as Color
}

export function mix(a: Color, b: Color, share: number): Color {
  return a.map((value, i) => value + (b[i] - value) * share) as Color
}

/** Such as `#c89b77`. Fewer digits would turn beige walls green or pink. */
export function toHex(color: Color): string {
  return `#${color.map((value) => Math.min(255, Math.max(0, Math.round(value))).toString(16).padStart(2, '0')).join('')}`
}
