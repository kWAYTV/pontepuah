import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { gunzipSync } from 'node:zlib'
import sharp from 'sharp'
import { MotionMaker, type SourceClip } from './motions.ts'
import { type Bone, bindJoints, BONES } from './skeleton.ts'
import { FROM_THE_BACK, FROM_THE_FRONT, getUp } from './getting-up.ts'

/** Packs the people of `source` with poses that are ready to draw: node modeling/people/pack.ts */
const SOURCE = join(import.meta.dirname, 'source')
const OUTPUT = join(import.meta.dirname, '../../public/people')
const PICTURE_SIZES = { large: 4096, small: 2048 }
const NEAR = 1
const FAR = 2

type Range = [start: number, length: number]
interface SourceLevel {
  vertices: number
  position: Range
  normal: Range
  uv: Range
  skin: Range
  index: Range
  ranges: Range[]
}
interface SourceHeader {
  people: { name: string; female: number; tone: [number, number] }[]
  levels: SourceLevel[]
  clips: Record<string, Omit<SourceClip, 'data'> & { data: Range }>[]
  clipBones: Bone[]
}

const file = gunzipSync(await readFile(join(SOURCE, 'people.bin.gz')))
const bytes = new Uint8Array(file).buffer
const headerLength = file.readUInt32LE(4)
const header: SourceHeader = JSON.parse(file.toString('utf8', 8, 8 + headerLength))
const read = <T>(Type: new (buffer: ArrayBuffer) => T, [start, length]: Range): T =>
  new Type(bytes.slice(8 + headerLength + start, 8 + headerLength + start + length))

const sections: Uint8Array[] = []
let written = 0
function put(array: ArrayBufferView): Range {
  const section = new Uint8Array(array.buffer, array.byteOffset, array.byteLength)
  const start = written
  const padded = new Uint8Array(Math.ceil(section.length / 4) * 4)
  padded.set(section)
  sections.push(padded)
  written += padded.length
  return [start, section.length]
}

const levels = [NEAR, FAR].map((number) => {
  const level = header.levels[number]
  return {
    position: put(read(Int16Array, level.position)),
    normal: put(read(Int8Array, level.normal)),
    uv: put(read(Uint16Array, level.uv)),
    skin: put(read(Uint8Array, level.skin)),
    index: put(read(Uint32Array, level.index)),
    ranges: level.ranges,
  }
})
const motions = header.clips.map((clips, sex) => {
  const maker = new MotionMaker(sex === 1, header.clipBones)
  const clip = (name: string): SourceClip => ({ ...clips[name], data: read(Int16Array, clips[name].data) })
  const made = {
    walk: maker.walk(clip('walk')),
    stroll: maker.walk(clip('stroll')),
    run: maker.walk(clip('walk'), 1.55, 0.95),
    idle: maker.stand(clip('idle')),
    look: maker.stand(clip('idle_look_around')),
    talk: maker.stand(clip('talk')),
    listen: maker.stand(clip('listen')),
    text: maker.stand(clip('phone_text')),
    phone: maker.stand(clip('phone_talk')),
    ride: maker.ride(clip('idle')),
    riseFromFront: getUp(FROM_THE_FRONT, bindJoints(sex === 1)),
    riseFromBack: getUp(FROM_THE_BACK, bindJoints(sex === 1)),
  }
  return Object.fromEntries(
    Object.entries(made).map(([name, { length, travel, poses }]) => [
      name,
      { length, travel, frames: poses.length, poses: put(Float32Array.from(poses.flat())) },
    ]),
  )
})
const people = header.people.map(({ name, female, tone }) => ({ name, sex: female, tone }))
const joints = [false, true].map((female) => {
  const bind = bindJoints(female)
  return BONES.flatMap((bone) => bind[bone].toArray())
})
const json = Buffer.from(JSON.stringify({ people, levels, motions, joints }))
const paddedJson = Buffer.concat([json, Buffer.alloc((4 - (json.length % 4)) % 4, ' ')])
const length = Buffer.alloc(4)
length.writeUInt32LE(paddedJson.length)

await mkdir(OUTPUT, { recursive: true })
await writeFile(join(OUTPUT, 'people.bin'), Buffer.concat([length, paddedJson, ...sections]))
const picture = await sharp(join(SOURCE, 'people.webp')).raw().toBuffer({ resolveWithObject: true })
for (const [name, size] of Object.entries(PICTURE_SIZES)) {
  // The alpha channel says what can be dyed, so colors must not be mixed with it.
  const raw = { raw: { width: picture.info.width, height: picture.info.height, channels: 4 as const } }
  const colors = await sharp(picture.data, raw).removeAlpha().resize(size).raw().toBuffer()
  const alpha = await sharp(picture.data, raw).extractChannel(3).resize(size).raw().toBuffer()
  await sharp(colors, { raw: { width: size, height: size, channels: 3 } })
    .joinChannel(alpha, { raw: { width: size, height: size, channels: 1 } })
    .webp({ quality: 78, alphaQuality: 80, exact: true })
    .toFile(join(OUTPUT, `people-${name}.webp`))
}
console.log(people.length, 'people,', Object.keys(motions[0]).length, 'motions,', Math.round(written / 1000), 'KB')
