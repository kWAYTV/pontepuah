/** Stores numbers as the difference from the one `stride` places before, which compresses far better. */
export function toSteps(values: readonly number[], stride: number): number[] {
  return values.map((value, i) => (i < stride ? value : value - values[i - stride]))
}

export function fromSteps(steps: readonly number[], stride: number): number[] {
  const values = steps.slice()
  for (let i = stride; i < values.length; i++) values[i] += values[i - stride]
  return values
}
