import { CanvasTexture, Group, SRGBColorSpace, Sprite, SpriteMaterial } from 'three'
import type { WallCollisions } from '../buildings/wall-collisions.ts'
import { Falls } from '../falls/falls.ts'
import type { StrikingVehicles } from '../falls/striking-vehicles.ts'
import type { Footing } from '../ground/footing.ts'
import type { Terrain } from '../ground/terrain.ts'
import { Figures, type Pose } from '../people/figures.ts'
import type { PeopleData } from '../people/people-file.ts'
import { separate } from '../people/personal-space.ts'
import { randomOutfit } from '../people/wardrobe.ts'
import type { Hazard } from '../player/hazard.ts'
import type { JobKind } from './errand.ts'
import type { JobOffer } from './job-offer.ts'
import { paintJobSign } from './job-sign.ts'

const MOST = 10
const DRAWN_WITHIN = 140
const RADIUS = 0.35
const KNEES = 0.4
const PERSONAL_SPACE = 0.35
const SIGN = { height: 2.45, size: 0.62, smallest: 0.034 }
const PIXELS = 128

interface Surroundings {
  terrain: Terrain
  footing: Footing
  walls: WallCollisions
}

/** The people who have work for the player, each with a sign over their head. */
export class JobGivers extends Group {
  readonly falls: Falls
  private readonly figures: Figures
  private readonly places = new Map<JobOffer, number>()
  private readonly poses: (Pose | undefined)[] = Array(MOST).fill(undefined)
  private readonly signs: Sprite[]
  private readonly pictures: Record<JobKind, CanvasTexture>
  private readonly surroundings: Surroundings

  constructor(people: PeopleData, surroundings: Surroundings, vehicles: StrikingVehicles) {
    super()
    this.surroundings = surroundings
    this.figures = new Figures(people, MOST)
    this.falls = new Falls(this.figures, people, surroundings, vehicles)
    for (let i = 0; i < MOST; i++) this.figures.dress(i, randomOutfit(people.people))
    this.pictures = { taxi: paintSign('taxi'), delivery: paintSign('delivery'), race: paintSign('race') }
    this.signs = Array.from({ length: MOST }, () => new Sprite(new SpriteMaterial({ transparent: true, toneMapped: false })))
    this.add(this.figures, ...this.signs)
  }

  update(seconds: number, people: JobOffer[], player: Hazard) {
    const near = people
      .filter(({ x, z, state }) => state === 'riding' || (Math.hypot(x - player.x, z - player.z) < DRAWN_WITHIN && this.surroundings.terrain.isLoaded(x, z)))
      .slice(0, MOST)
    for (const [offer, i] of this.places) {
      if (near.includes(offer) && offer.state !== 'riding') continue
      this.forget(i)
      if (offer.state !== 'riding') this.places.delete(offer)
    }
    for (const sign of this.signs) sign.visible = false
    for (const offer of near) {
      const i = this.placeOf(offer)
      if (offer.state === 'riding') continue
      const pose = (this.poses[i] ??= this.standing(offer))
      this.updatePerson(i, pose, seconds, player)
      Object.assign(offer, { x: pose.x, z: pose.z, isDown: this.falls.isDown(i) })
      if (offer.state === 'waiting' && !offer.isDown) this.putSign(this.signs[i], offer.plan.kind, pose, player)
    }
    this.figures.draw(this.poses, seconds, player)
  }

  /** They make room for the player, and vehicles can knock them down. */
  private updatePerson(i: number, pose: Pose, seconds: number, player: Hazard) {
    if (this.falls.update(i, pose, seconds)) return
    pose.motion = 'look'
    if (player.isOnFoot) {
      separate(pose, player, player.radius + PERSONAL_SPACE, (x, z) => {
        pose.x += x
        pose.z += z
        this.keepClear(pose)
      })
    }
    this.falls.strike(i, pose)
  }

  private forget(i: number) {
    const pose = this.poses[i]
    if (pose) this.falls.forget(i, pose)
    this.poses[i] = undefined
  }

  /** Someone keeps their clothes for as long as they are there. */
  private placeOf(offer: JobOffer): number {
    const known = this.places.get(offer)
    if (known !== undefined) return known
    const taken = new Set(this.places.values())
    const free = Array.from({ length: MOST }, (_, i) => i).find((i) => !taken.has(i))!
    this.places.set(offer, free)
    return free
  }

  private standing({ x, z, heading }: JobOffer): Pose {
    const pose: Pose = { x, y: 0, z, heading, motion: 'look', travelled: 0, size: 1 }
    this.keepClear(pose)
    return pose
  }

  private keepClear(pose: Pose) {
    const { footing, walls } = this.surroundings
    pose.y = footing.heightAt(pose.x, pose.z, pose.y)
    const clear = walls.pushOut(pose.x, pose.z, RADIUS, pose.y + KNEES)
    if (clear) Object.assign(pose, { x: clear.x, z: clear.z })
  }

  private putSign(sign: Sprite, kind: JobKind, { x, y, z }: Pose, eye: { x: number; z: number }) {
    const size = Math.max(SIGN.size, Math.hypot(x - eye.x, z - eye.z) * SIGN.smallest)
    if (sign.material.map !== this.pictures[kind]) {
      sign.material.map = this.pictures[kind]
      sign.material.needsUpdate = true
    }
    sign.visible = true
    sign.scale.set(size, size, 1)
    sign.position.set(x, y + SIGN.height + size / 2 - SIGN.size / 2, z)
  }
}

function paintSign(kind: JobKind): CanvasTexture {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = PIXELS
  paintJobSign(canvas.getContext('2d')!, kind, PIXELS / 2, PIXELS / 2, PIXELS / 2 - 1)
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  return texture
}
