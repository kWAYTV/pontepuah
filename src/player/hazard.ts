/** What everyone else needs to know about the player to get out of the way. */
export interface Hazard {
  x: number
  z: number
  velocityX: number
  velocityZ: number
  radius: number
  isOnFoot: boolean
}
