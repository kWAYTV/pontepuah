import type { ErrandPlan } from './errand.ts'

/** Work that someone in the street has for the player. */
export interface JobOffer {
  plan: ErrandPlan
  /** The place they are at. */
  from: string
  x: number
  z: number
  /** Where they look, which is the street. */
  heading: number
  /** Whether they wait for the player, ride with them, or have been helped and stay there for a while. */
  state: 'waiting' | 'riding' | 'helped'
  /** Nobody gives work while they are lying on the ground. */
  isDown?: boolean
}
