import { HALF_SIZE } from '../../city-format/area.ts'

const CLOSEST = 6
const FARTHEST = 0.11
const TAP_DISTANCE = 8

/** Which part of the city the map shows, and how fingers and the mouse move it. */
export class MapView {
  x = 0
  z = 0
  /** Pixels per metre. */
  scale = 0.6
  private readonly fingers = new Map<number, { x: number; y: number }>()
  private moved = 0
  private readonly canvas: HTMLCanvasElement
  private readonly onChange: () => void
  private readonly onTap: (x: number, z: number) => void

  constructor(canvas: HTMLCanvasElement, onChange: () => void, onTap: (x: number, z: number) => void) {
    this.canvas = canvas
    this.onChange = onChange
    this.onTap = onTap
    canvas.addEventListener('pointerdown', (event) => this.press(event))
    canvas.addEventListener('pointermove', (event) => this.drag(event))
    canvas.addEventListener('pointerup', (event) => this.lift(event))
    canvas.addEventListener('pointercancel', ({ pointerId }) => this.fingers.delete(pointerId))
    canvas.addEventListener('wheel', (event) => {
      event.preventDefault()
      this.zoom(Math.exp(-event.deltaY * 0.0015), event.offsetX, event.offsetY)
    }, { passive: false })
  }

  centerOn(x: number, z: number, scale = this.scale) {
    this.scale = scale
    this.x = clamp(x)
    this.z = clamp(z)
    this.onChange()
  }

  toWorld(pixelX: number, pixelY: number) {
    return {
      x: this.x + (pixelX - this.canvas.clientWidth / 2) / this.scale,
      z: this.z + (pixelY - this.canvas.clientHeight / 2) / this.scale,
    }
  }

  toPixels(x: number, z: number) {
    return {
      x: (x - this.x) * this.scale + this.canvas.clientWidth / 2,
      y: (z - this.z) * this.scale + this.canvas.clientHeight / 2,
    }
  }

  private press({ pointerId, offsetX, offsetY }: PointerEvent) {
    this.canvas.setPointerCapture(pointerId)
    if (this.fingers.size === 0) this.moved = 0
    this.fingers.set(pointerId, { x: offsetX, y: offsetY })
  }

  private drag({ pointerId, offsetX, offsetY }: PointerEvent) {
    const finger = this.fingers.get(pointerId)
    if (!finger) return
    const other = [...this.fingers].find(([id]) => id !== pointerId)?.[1]
    this.moved += Math.hypot(offsetX - finger.x, offsetY - finger.y)
    const before = other && Math.hypot(finger.x - other.x, finger.y - other.y)
    const share = other ? 0.5 : 1
    this.x = clamp(this.x - ((offsetX - finger.x) * share) / this.scale)
    this.z = clamp(this.z - ((offsetY - finger.y) * share) / this.scale)
    this.fingers.set(pointerId, { x: offsetX, y: offsetY })
    if (other && before) {
      const now = Math.hypot(offsetX - other.x, offsetY - other.y)
      this.zoom(now / before, (offsetX + other.x) / 2, (offsetY + other.y) / 2)
    }
    this.onChange()
  }

  private lift({ pointerId, offsetX, offsetY }: PointerEvent) {
    const wasTap = this.fingers.size === 1 && this.fingers.has(pointerId) && this.moved < TAP_DISTANCE
    this.fingers.delete(pointerId)
    if (!wasTap) return
    const { x, z } = this.toWorld(offsetX, offsetY)
    this.onTap(x, z)
  }

  /** Keeps the point under the finger where it is. */
  private zoom(factor: number, pixelX: number, pixelY: number) {
    const before = this.toWorld(pixelX, pixelY)
    this.scale = Math.min(Math.max(this.scale * factor, FARTHEST), CLOSEST)
    const after = this.toWorld(pixelX, pixelY)
    this.x = clamp(this.x + before.x - after.x)
    this.z = clamp(this.z + before.z - after.z)
    this.onChange()
  }
}

function clamp(value: number): number {
  return Math.min(Math.max(value, -HALF_SIZE), HALF_SIZE)
}
