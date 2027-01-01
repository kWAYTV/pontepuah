import { Color } from 'three'

/** Values shared by every material that reacts to the time of day. */
export class Daylight {
  /** 0 by day, 1 by night. */
  readonly night = { value: 0 }
  /** 0 when dry, 1 when raining. */
  readonly wetness = { value: 0 }
  readonly horizonColor = { value: new Color() }
  readonly skyColor = { value: new Color() }
}
