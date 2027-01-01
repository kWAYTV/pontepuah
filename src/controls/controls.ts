export type Action = 'enter' | 'accept' | 'jump' | 'horn' | 'camera' | 'map' | 'menu' | 'recover'

/** What the player wants to do, whichever device they use. */
export class Controls {
  /** -1 to 1: right, and forward. */
  moveX = 0
  moveY = 0
  isRunning = false
  isBraking = false
  /** Radians turned since the last frame. */
  lookX = 0
  lookY = 0
  private readonly pressed = new Set<Action>()

  press(action: Action) {
    this.pressed.add(action)
  }

  /** True once for each press. */
  take(action: Action): boolean {
    return this.pressed.delete(action)
  }

  takeLook(): { x: number; y: number } {
    const look = { x: this.lookX, y: this.lookY }
    this.lookX = this.lookY = 0
    return look
  }

  release() {
    this.moveX = this.moveY = this.lookX = this.lookY = 0
    this.isRunning = this.isBraking = false
    this.pressed.clear()
  }
}
