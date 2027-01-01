import { element } from '../interface/element.ts'
import type { Controls } from './controls.ts'

const REACH = 52
const RUNNING_PUSH = 0.92

/** Follows the thumb. Pushing it all the way runs. */
export class TouchStick {
  private readonly knob = element('span')
  readonly content = element('div', { className: 'touch-stick' }, this.knob)
  private finger: number | undefined
  private readonly controls: Controls

  constructor(controls: Controls) {
    this.controls = controls
    this.content.addEventListener('pointerdown', (event) => {
      event.preventDefault()
      this.finger = event.pointerId
      this.content.setPointerCapture(event.pointerId)
      this.push(event)
    })
    this.content.addEventListener('pointermove', (event) => {
      if (event.pointerId === this.finger) this.push(event)
    })
    const lift = ({ pointerId }: PointerEvent) => {
      if (pointerId !== this.finger) return
      this.finger = undefined
      this.apply(0, 0)
    }
    this.content.addEventListener('pointerup', lift)
    this.content.addEventListener('pointercancel', lift)
  }

  private push({ clientX, clientY }: PointerEvent) {
    const { left, top, width, height } = this.content.getBoundingClientRect()
    const x = (clientX - left - width / 2) / REACH
    const y = (clientY - top - height / 2) / REACH
    const length = Math.max(Math.hypot(x, y), 1)
    this.apply(x / length, y / length)
  }

  private apply(x: number, y: number) {
    this.knob.style.translate = `${x * REACH}px ${y * REACH}px`
    this.controls.moveX = x
    this.controls.moveY = -y
    this.controls.isRunning = Math.hypot(x, y) > RUNNING_PUSH
  }
}
