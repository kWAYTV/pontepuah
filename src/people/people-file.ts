export interface MotionRecord {
  /** Seconds. */
  length: number
  /** Metres covered by one loop, or 0 for standing. */
  travel: number
  frames: number
  poses: Float32Array
}

export type MotionName = 'walk' | 'stroll' | 'run' | 'idle' | 'look' | 'talk' | 'listen' | 'text' | 'phone' | 'ride' | 'riseFromFront' | 'riseFromBack'

export interface PersonModel {
  name: string
  /** 0 for men and 1 for women. */
  sex: 0 | 1
  /** How light the top and what covers the legs are, or 0 for clothes that keep their color. */
  tone: [top: number, legs: number]
}

export interface BodyDetail {
  position: Int16Array
  normal: Int8Array
  uv: Uint16Array
  skin: Uint8Array
  index: Uint32Array
  /** Where each person is in `index`: start and count. */
  ranges: [number, number][]
}

export interface PeopleData {
  people: PersonModel[]
  /** For people nearby and far away. */
  levels: [near: BodyDetail, far: BodyDetail]
  motions: Record<MotionName, MotionRecord>[]
  /** x, y and z of each bone's joint before it moves, for men and women. */
  joints: number[][]
  picture: ImageBitmap
}

type Range = [start: number, length: number]
type NumberArray<T> = new (buffer: ArrayBuffer, start: number, length: number) => T

const FOLDER = `${import.meta.env.BASE_URL}people`

export async function readPeople(pictureSize: 'large' | 'small'): Promise<PeopleData> {
  const [bytes, picture] = await Promise.all([
    read('people.bin').then((response) => response.arrayBuffer()),
    read(`people-${pictureSize}.webp`).then((response) => response.blob()),
  ])
  const headerLength = new DataView(bytes).getUint32(0, true)
  const header = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 4, headerLength)))
  const start = 4 + headerLength
  const array = <T>(Type: NumberArray<T> & { BYTES_PER_ELEMENT: number }, [from, length]: Range) =>
    new Type(bytes, start + from, length / Type.BYTES_PER_ELEMENT)
  return {
    people: header.people,
    levels: header.levels.map((level: Record<string, Range> & { ranges: [number, number][] }) => ({
      position: array(Int16Array, level.position),
      normal: array(Int8Array, level.normal),
      uv: array(Uint16Array, level.uv),
      skin: array(Uint8Array, level.skin),
      index: array(Uint32Array, level.index),
      ranges: level.ranges,
    })),
    motions: header.motions.map((motions: Record<MotionName, { poses: Range }>) =>
      Object.fromEntries(Object.entries(motions).map(([name, motion]) => [name, { ...motion, poses: array(Float32Array, motion.poses) }])),
    ),
    joints: header.joints,
    // The alpha channel says what can be dyed, so colors must not be mixed with it.
    picture: await createImageBitmap(picture, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }),
  }
}

async function read(name: string): Promise<Response> {
  const response = await fetch(`${FOLDER}/${name}?v=${__CITY_VERSION__}`)
  if (!response.ok) throw new Error(`${name} did not load: ${response.status}`)
  return response
}
