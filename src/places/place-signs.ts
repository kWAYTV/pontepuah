import { CanvasTexture, Group, LinearFilter, SRGBColorSpace, Sprite, SpriteMaterial } from 'three'
import type { PlaceKind } from '../../city-format/city.ts'
import type { Terrain } from '../ground/terrain.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import type { Place } from './place.ts'

const MOST_SIGNS = 9
const FARTHEST = 48
const CLOSEST = 5
const SECONDS_BETWEEN_CHANGES = 0.5
const HEIGHT = 3.3
const TEXT_HEIGHT = 0.46
const PIXELS = 64
const FONT = `600 ${PIXELS * 0.62}px Overpass, sans-serif`

interface Sign {
  place: Place
  sprite: Sprite
}

/** Shops, bars and hotels have their name over the door already. */
const WITHOUT_SIGNBOARD = new Set<PlaceKind>(['landmark', 'culture', 'square', 'park', 'sport'])

/** Names of the monuments and squares around the player. */
export class PlaceSigns extends Group {
  private readonly signs = new Map<Place, Sign>()
  private readonly doors = new Map<Place, { x: number; z: number }>()
  private sinceChange = Infinity
  private readonly places: Place[]
  private readonly streets: StreetNetwork
  private readonly terrain: Terrain

  constructor(places: Place[], streets: StreetNetwork, terrain: Terrain) {
    super()
    this.places = places.filter(({ kind }) => WITHOUT_SIGNBOARD.has(kind))
    this.streets = streets
    this.terrain = terrain
  }

  update(seconds: number, x: number, z: number) {
    this.sinceChange += seconds
    if (this.sinceChange < SECONDS_BETWEEN_CHANGES) return
    this.sinceChange = 0
    const distanceTo = (place: Place) => Math.hypot(place.x - x, place.z - z)
    const nearest = this.places
      .filter((place) => distanceTo(place) < FARTHEST && distanceTo(place) > CLOSEST)
      .sort((a, b) => distanceTo(a) - distanceTo(b))
      .slice(0, MOST_SIGNS)
    for (const place of this.signs.keys()) if (!nearest.includes(place)) this.takeDown(place)
    for (const place of nearest) if (!this.signs.has(place)) this.putUp(place)
  }

  private putUp(place: Place) {
    const sprite = createSprite(place.name)
    const door = this.doorOf(place)
    sprite.position.set(door.x, this.terrain.heightAt(door.x, door.z) + HEIGHT, door.z)
    this.signs.set(place, { place, sprite })
    this.add(sprite)
  }

  private takeDown(place: Place) {
    const { sprite } = this.signs.get(place)!
    this.remove(sprite)
    sprite.material.map?.dispose()
    sprite.material.dispose()
    this.signs.delete(place)
  }

  /** The edge of the street closest to the place, because most places are mapped inside their building. */
  private doorOf(place: Place): { x: number; z: number } {
    const known = this.doors.get(place)
    if (known) return known
    const street = this.streets.nearest(place.x, place.z, 40, ({ name }) => name !== '')
    const share = street && Math.min(street.street.width / 2 / (street.distance || 1), 1)
    const door =
      street && share !== undefined
        ? { x: street.x + (place.x - street.x) * share, z: street.z + (place.z - street.z) * share }
        : place
    this.doors.set(place, door)
    return door
  }
}

function createSprite(name: string): Sprite {
  const canvas = document.createElement('canvas')
  const context = canvas.getContext('2d')!
  context.font = FONT
  canvas.width = Math.ceil(context.measureText(name).width) + PIXELS * 0.7
  canvas.height = PIXELS
  context.fillStyle = '#f3f0e8'
  context.beginPath()
  context.roundRect(0, 0, canvas.width, canvas.height, 12)
  context.fill()
  context.font = FONT
  context.fillStyle = '#1d2430'
  context.textBaseline = 'middle'
  context.fillText(name, PIXELS * 0.35, PIXELS * 0.56)

  const map = new CanvasTexture(canvas)
  map.colorSpace = SRGBColorSpace
  map.minFilter = LinearFilter
  map.generateMipmaps = false
  const sprite = new Sprite(new SpriteMaterial({ map, transparent: true, toneMapped: false }))
  sprite.scale.set((TEXT_HEIGHT * canvas.width) / canvas.height, TEXT_HEIGHT, 1)
  return sprite
}
