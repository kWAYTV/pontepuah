import type { WebGLRenderer } from 'three'

const SECONDS_BETWEEN_CHANGES = 2
const SLOW_FRAME = 1 / 42
const FAST_FRAME = 1 / 57
const LOWEST_RATIO = 0.7

/** Lowers the resolution when frames take too long and raises it again when there is room. */
export class Resolution {
  private ratio: number
  private average = 1 / 60
  private sinceChange = 0
  private readonly renderer: WebGLRenderer
  private readonly highest: number

  constructor(renderer: WebGLRenderer, highest: number) {
    this.renderer = renderer
    this.highest = Math.min(devicePixelRatio, highest)
    this.ratio = this.highest
    renderer.setPixelRatio(this.ratio)
  }

  update(seconds: number) {
    this.average += (seconds - this.average) * 0.04
    this.sinceChange += seconds
    if (this.sinceChange < SECONDS_BETWEEN_CHANGES) return
    if (this.average > SLOW_FRAME) this.change(Math.max(this.ratio * 0.85, LOWEST_RATIO))
    else if (this.average < FAST_FRAME) this.change(Math.min(this.ratio * 1.08, this.highest))
  }

  private change(ratio: number) {
    this.sinceChange = 0
    if (ratio === this.ratio) return
    this.ratio = ratio
    this.renderer.setPixelRatio(ratio)
  }
}
