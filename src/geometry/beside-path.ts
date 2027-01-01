import type { Path } from './path.ts'

const SHARPEST_CORNER = 0.35

/** A path that runs `offset` metres to the right of another, or to the left when it is negative. */
export function besidePath(path: Path, offset: number): Path {
  const beside = new Float32Array(path.length)
  const last = path.length - 2
  for (let i = 0; i <= last; i += 2) {
    const before = directionAt(path, Math.max(i - 2, 0))
    const after = directionAt(path, Math.min(i, last - 2))
    const [x, z] = [before[0] + after[0], before[1] + after[1]]
    const length = Math.hypot(x, z) || 1
    const stretch = offset / Math.max((x * after[0] + z * after[1]) / length, SHARPEST_CORNER)
    beside[i] = path[i] - (z / length) * stretch
    beside[i + 1] = path[i + 1] + (x / length) * stretch
  }
  return beside
}

function directionAt(path: Path, i: number): [x: number, z: number] {
  const [dx, dz] = [path[i + 2] - path[i], path[i + 3] - path[i + 1]]
  const length = Math.hypot(dx, dz) || 1
  return [dx / length, dz / length]
}
