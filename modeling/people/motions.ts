import { Quaternion, Vector3 } from 'three'
import { type FootGoal, placeLegs } from './legs.ts'
import { ANKLE, type Bone, bindJoints, BONES, encodePose, HIP, HIP_SIDE, LEG } from './skeleton.ts'

export interface SourceClip {
  frames: number
  length: number
  data: Int16Array
  /** Left and right ankles from the pelvis, for the clips that walk. */
  feet?: [number, number, number][][]
}

export interface Motion {
  /** Seconds. */
  length: number
  /** Metres covered by one loop. */
  travel: number
  poses: number[][]
}

const RIGHT = new Vector3(1, 0, 0)
/** Part of a step in which the foot is on the ground. */
const STANCE = 0.58
const STANDING_FPS = 5
const FOOT_LENGTH = 0.15
const PELVIS_OVER_HIP = 0.04

export class MotionMaker {
  private readonly clipBones: Bone[]
  private readonly bind: ReturnType<typeof bindJoints>

  constructor(female: boolean, clipBones: Bone[]) {
    this.bind = bindJoints(female)
    this.clipBones = clipBones
  }

  /** `stretch` lengthens the steps, and `armBend` lifts the forearms, which turns a walk into a run. */
  walk(clip: SourceClip, stretch = 1, armBend = 0): Motion {
    const feet = clip.feet!.map((pair) => pair.map(([, y, z]) => ({ y, z: z * stretch })))
    const lift = highestHips(feet)
    const all = feet.flat()
    const travel = (Math.max(...all.map(({ z }) => z)) - Math.min(...all.map(({ z }) => z))) / STANCE
    const poses = feet.slice(0, -1).map((pair, frame) => {
      const ground = Math.min(...pair.map(({ y }) => y))
      const hips = new Vector3(0, ANKLE + lift - ground, 0)
      const goals = pair.map(({ y, z }, side) => footGoal(y - ground, z, side)) as [FootGoal, FootGoal]
      const turns = this.turnsAt(clip, frame)
      if (armBend > 0) for (const side of ['L', 'R'] as const) bendElbow(turns, side, armBend)
      return this.pose({ ...turns, ...placeLegs(hips, goals) }, hips)
    })
    return { length: clip.length, travel, poses }
  }

  stand(clip: SourceClip): Motion {
    const hips = new Vector3(0, HIP - 0.006, 0)
    const count = Math.max(Math.round(clip.length * STANDING_FPS), 1)
    const goals: [FootGoal, FootGoal] = [
      { ankle: new Vector3(HIP_SIDE + 0.03, ANKLE, 0.02), pitch: 0 },
      { ankle: new Vector3(-HIP_SIDE - 0.03, ANKLE, -0.02), pitch: 0 },
    ]
    const poses = Array.from({ length: count }, (_, i) =>
      this.pose({ ...this.turnsAt(clip, Math.round((i / count) * (clip.frames - 1))), ...placeLegs(hips, goals) }, hips),
    )
    return { length: clip.length, travel: 0, poses }
  }

  /** Standing on a scooter with both hands on the handlebar. */
  ride(clip: SourceClip): Motion {
    const hips = new Vector3(0, HIP - 0.03, 0)
    const goals: [FootGoal, FootGoal] = [
      { ankle: new Vector3(0.04, ANKLE, 0.16), pitch: 0 },
      { ankle: new Vector3(-0.05, ANKLE, -0.16), pitch: 0 },
    ]
    const turns = this.turnsAt(clip, 0)
    for (const side of ['L', 'R'] as const) {
      turns[`UPPER_ARM_${side}`] = new Quaternion().setFromAxisAngle(RIGHT, -0.75)
      turns[`FOREARM_${side}`] = new Quaternion().setFromAxisAngle(RIGHT, -1.25)
      turns[`HAND_${side}`] = new Quaternion().setFromAxisAngle(RIGHT, -1.35)
    }
    return { length: 1, travel: 0, poses: [this.pose({ ...turns, ...placeLegs(hips, goals) }, hips)] }
  }

  private pose(turns: Partial<Record<Bone, Quaternion>>, hips: Vector3): number[] {
    const complete = Object.fromEntries(BONES.map((bone) => [bone, turns[bone] ?? new Quaternion()])) as Record<Bone, Quaternion>
    return encodePose(this.bind, complete, hips.clone().add(new Vector3(0, PELVIS_OVER_HIP, 0)))
  }

  private turnsAt({ data }: SourceClip, frame: number): Partial<Record<Bone, Quaternion>> {
    return Object.fromEntries(
      this.clipBones.map((bone, i) => {
        const start = (frame * this.clipBones.length + i) * 4
        return [bone, new Quaternion(...(data.subarray(start, start + 4) as unknown as [number, number, number, number])).normalize()]
      }),
    )
  }
}

/** As high as the hips can be without any foot out of reach, measured from the pelvis of the recording. */
function highestHips(feet: { y: number; z: number }[][]): number {
  return Math.min(...feet.flat().map(({ y, z }) => y + Math.sqrt((LEG * 0.995) ** 2 - z * z)))
}

function footGoal(height: number, z: number, side: number): FootGoal {
  const ankle = new Vector3((side === 0 ? 1 : -1) * HIP_SIDE * 0.75, ANKLE + height, z)
  const isBehind = z < 0.02
  const pitch = isBehind ? Math.asin(Math.min(height / FOOT_LENGTH, 0.95)) : -Math.min(z * 0.9, 0.35)
  return { ankle, pitch, bendsToes: isBehind }
}

function bendElbow(turns: Partial<Record<Bone, Quaternion>>, side: 'L' | 'R', angle: number) {
  const bend = new Quaternion().setFromAxisAngle(RIGHT, -angle)
  for (const bone of [`FOREARM_${side}`, `HAND_${side}`] as const) turns[bone] = turns[bone]!.clone().premultiply(bend)
}
