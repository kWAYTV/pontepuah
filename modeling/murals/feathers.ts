/** One stroke of the brush, in metres. */
export interface Feather {
  x: number
  y: number
  angle: number
  length: number
  /** From 0, night blue, through 1, sky blue, to 1.6, white. */
  light: number
}

const TONES: [light: number, color: [number, number, number]][] = [
  [0, [7, 20, 48]],
  [0.5, [22, 82, 152]],
  [1, [84, 170, 236]],
  [1.6, [238, 248, 255]],
]

export function featherAt([x, y]: [number, number], angle: number, length: number, light: number): Feather {
  return { x, y, angle, length, light }
}

export function strokesOf(feathers: Feather[], px: (x: number) => string, py: (y: number) => string, width: number): string {
  return feathers
    .map(({ x, y, angle, length, light }) => {
      const [dx, dy] = [Math.cos(angle) * length, Math.sin(angle) * length]
      const bend = 0.12
      const middle = `${px(x + dx / 2 - dy * bend)} ${py(y + dy / 2 + dx * bend)}`
      return `<path d="M${px(x)} ${py(y)}Q${middle} ${px(x + dx)} ${py(y + dy)}" stroke="rgb(${toneOf(light)})" stroke-width="${width * (0.6 + length * 3)}" stroke-linecap="round" fill="none" opacity=".85"/>`
    })
    .join('')
}

function toneOf(light: number): number[] {
  const next = Math.max(TONES.findIndex(([level]) => level >= light), 1)
  const [[low, dark], [high, bright]] = [TONES[next - 1], TONES[next]]
  const share = Math.min(Math.max((light - low) / (high - low), 0), 1)
  return dark.map((channel, i) => Math.round(channel + (bright[i] - channel) * share))
}
