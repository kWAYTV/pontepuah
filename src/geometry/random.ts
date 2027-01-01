/** Repeatable randomness: the same seed always gives the same number from 0 to 1. */
export function seededRandom(a: number, b = 0): number {
  const value = Math.sin(a * 127.1 + b * 311.7) * 43758.5453
  return value - Math.floor(value)
}

export function pick<T>(options: readonly T[], random = Math.random()): T {
  return options[Math.floor(random * options.length)]
}
