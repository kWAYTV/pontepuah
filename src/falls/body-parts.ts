/**
 * The points a falling body is made of. This folder is adapted from the falls of Slop New York,
 * (c) 2026 Mr.doob, MIT licence: see NOTICE.md.
 */
export const PART = {
  HIP_L: 0, HIP_R: 1, SPINE: 2, NECK: 3, HEAD: 4, SHOULDER_L: 5, SHOULDER_R: 6, ELBOW_L: 7, ELBOW_R: 8,
  WRIST_L: 9, WRIST_R: 10, KNEE_L: 11, KNEE_R: 12, ANKLE_L: 13, ANKLE_R: 14, TOE_L: 15, TOE_R: 16,
} as const

export const PARTS = 17

/** Three numbers for each part. */
export type Points = Float64Array

/** Kilos, for someone who weighs 75. */
export const MASSES = [11, 11, 14, 3, 5, 4, 4, 2, 2, 1, 1, 5, 5, 2.5, 2.5, 0.6, 0.6]
/** Metres, for someone 1.75 m tall. */
export const RADII = [0.1, 0.1, 0.12, 0.06, 0.1, 0.065, 0.065, 0.045, 0.045, 0.04, 0.04, 0.055, 0.055, 0.045, 0.045, 0.03, 0.03]

/** What moves along when each joint turns, left and right. */
export const ABOVE_SPINE = [PART.NECK, PART.HEAD, PART.SHOULDER_L, PART.SHOULDER_R, PART.ELBOW_L, PART.ELBOW_R, PART.WRIST_L, PART.WRIST_R]
export const ARM = [[PART.ELBOW_L, PART.WRIST_L], [PART.ELBOW_R, PART.WRIST_R]]
export const FOREARM = [[PART.WRIST_L], [PART.WRIST_R]]
export const LEG = [[PART.KNEE_L, PART.ANKLE_L, PART.TOE_L], [PART.KNEE_R, PART.ANKLE_R, PART.TOE_R]]
export const SHIN = [[PART.ANKLE_L, PART.TOE_L], [PART.ANKLE_R, PART.TOE_R]]
export const FOOT = [[PART.TOE_L], [PART.TOE_R]]

/** The joints of each arm and leg, left and right. */
export const ARMS = [
  { root: PART.SHOULDER_L, middle: PART.ELBOW_L, end: PART.WRIST_L, outward: 1 },
  { root: PART.SHOULDER_R, middle: PART.ELBOW_R, end: PART.WRIST_R, outward: -1 },
]
export const LEGS = [
  { root: PART.HIP_L, middle: PART.KNEE_L, end: PART.ANKLE_L, toe: PART.TOE_L, outward: 1 },
  { root: PART.HIP_R, middle: PART.KNEE_R, end: PART.ANKLE_R, toe: PART.TOE_R, outward: -1 },
]
