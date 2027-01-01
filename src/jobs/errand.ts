import type { Destination } from '../navigation/guide.ts'
import type { Player } from '../player/player.ts'

export type JobKind = 'taxi' | 'delivery' | 'race'

export interface Stop extends Destination {
  /** What to do there. */
  task: string
  radius: number
  mustStop: boolean
}

export interface ErrandPlan {
  kind: JobKind
  stops: Stop[]
  /** Seconds. Without it, the clock counts up. */
  timeLimit?: number
  pay: number
  needsCar?: boolean
}

export type Outcome = { pay: number; tip: number; seconds: number } | 'failed'

const STOPPED_SPEED = 1.5
/** The share of the pay that someone would tip for arriving at once. */
const HIGHEST_TIP = 0.5

/** A job made of places to reach in order. The clock starts at once. */
export class Errand {
  readonly plan: ErrandPlan
  private next = 0
  private elapsed = 0

  constructor(plan: ErrandPlan) {
    this.plan = plan
  }

  get stop(): Stop {
    return this.plan.stops[Math.min(this.next, this.plan.stops.length - 1)]
  }

  /** Seconds left, or seconds so far when there is no limit. */
  get clock(): number {
    const { timeLimit } = this.plan
    return timeLimit === undefined ? this.elapsed : Math.max(timeLimit - this.elapsed, 0)
  }

  update(seconds: number, player: Player): Outcome | undefined {
    this.elapsed += seconds
    const { timeLimit, stops } = this.plan
    if (timeLimit !== undefined && this.elapsed > timeLimit) return 'failed'
    if (!this.isAtStop(player)) return undefined
    this.next++
    return this.next < stops.length ? undefined : { pay: this.plan.pay, tip: this.tip, seconds: this.elapsed }
  }

  canDo(player: Player): boolean {
    return canDo(this.plan, player)
  }

  /** The sooner, the bigger. */
  private get tip(): number {
    const { timeLimit, pay } = this.plan
    return timeLimit === undefined ? 0 : Math.round(pay * HIGHEST_TIP * (this.clock / timeLimit))
  }

  private isAtStop(player: Player): boolean {
    const { x, z, radius, mustStop } = this.stop
    const isThere = Math.hypot(player.x - x, player.z - z) < radius
    return isThere && this.canDo(player) && (!mustStop || player.speed < STOPPED_SPEED || !player.vehicle)
  }
}

/** Nobody takes a passenger on a scooter. */
export function canDo({ needsCar }: ErrandPlan, { vehicle }: Player): boolean {
  return !needsCar || (vehicle !== undefined && vehicle.kind !== 'scooter')
}
