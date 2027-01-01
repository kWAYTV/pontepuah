import type { Point } from './projection.ts'

/** Joins lines that share an end into the longest possible ones. */
export function joinLines(lines: Point[][]): Point[][] {
  const pending = lines.filter((line) => line.length > 1).map((line) => [...line])
  const joined: Point[][] = []
  while (pending.length > 0) {
    const line = pending.pop()!
    let next = findNext(pending, line)
    while (next) {
      line.push(...next.slice(1))
      next = findNext(pending, line)
    }
    const continued = joined.findIndex((other) => touches(other[0], line.at(-1)!))
    if (continued === -1) joined.push(line)
    else joined[continued] = [...line, ...joined[continued].slice(1)]
  }
  return joined
}

function findNext(pending: Point[][], line: Point[]): Point[] | undefined {
  const end = line.at(-1)!
  if (touches(line[0], end)) return undefined
  const index = pending.findIndex((other) => touches(other[0], end) || touches(other.at(-1)!, end))
  if (index === -1) return undefined
  const [next] = pending.splice(index, 1)
  return touches(next[0], end) ? next : next.reverse()
}

function touches(a: Point, b: Point): boolean {
  return Math.abs(a.x - b.x) < 0.01 && Math.abs(a.z - b.z) < 0.01
}
