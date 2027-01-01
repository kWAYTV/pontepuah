import type { Action, Controls } from './controls.ts'

const DEAD_ZONE = 0.16
const LOOK_SPEED = 2.6
const BUTTONS: [index: number, action: Action][] = [
  [0, 'jump'],
  [3, 'enter'],
  [2, 'accept'],
  [1, 'recover'],
  [10, 'horn'],
  [11, 'camera'],
  [8, 'map'],
  [9, 'menu'],
]

/** Reads a console controller, if one is connected and in use. */
export class Gamepad {
  private readonly held = new Set<number>()
  private wasUsed = false

  update(seconds: number, controls: Controls) {
    const pad = navigator.getGamepads?.().find((candidate) => candidate?.mapping === 'standard')
    if (!pad) return
    const [moveX, moveY, lookX, lookY] = pad.axes.map((value) => (Math.abs(value) < DEAD_ZONE ? 0 : value))
    const pedals = pad.buttons[7].value - pad.buttons[6].value
    const isUsed = moveX !== 0 || moveY !== 0 || pedals !== 0
    if (isUsed || this.wasUsed) {
      controls.moveX = moveX
      controls.moveY = pedals || -moveY
      controls.isRunning = Math.hypot(moveX, moveY) > 0.95
    }
    this.wasUsed = isUsed
    if (pad.buttons[5].pressed) controls.isBraking = true
    else if (this.held.has(5)) controls.isBraking = false
    controls.lookX += lookX * LOOK_SPEED * seconds
    controls.lookY += lookY * LOOK_SPEED * 0.6 * seconds
    for (const [index, action] of BUTTONS) {
      if (pad.buttons[index]?.pressed && !this.held.has(index)) controls.press(action)
    }
    pad.buttons.forEach(({ pressed }, index) => (pressed ? this.held.add(index) : this.held.delete(index)))
  }
}
