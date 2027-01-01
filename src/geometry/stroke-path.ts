import type { Path } from './path.ts'

export function strokePath(context: OffscreenCanvasRenderingContext2D, path: Path, width: number) {
  context.lineWidth = width
  context.beginPath()
  for (let i = 0; i < path.length; i += 2) context.lineTo(path[i], path[i + 1])
  context.stroke()
}
