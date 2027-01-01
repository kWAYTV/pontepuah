import { type Group, InstancedMesh, Mesh, type Scene } from 'three'
import { placeInstance } from '../geometry/instances.ts'
import type { Terrain } from '../ground/terrain.ts'
import type { ModelLibrary } from '../models/model-library.ts'
import type { Place } from '../places/place.ts'
import type { Player } from '../player/player.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import { HIDING_PLACES } from './hiding-places.ts'

const REACH = 2.6
const HOVER = 0.5

/** Ravachol was a parrot who lived in a pharmacy by A Peregrina. His friends are still around. */
export class ParrotHunt {
  readonly parrots: Place[]
  private readonly meshes: InstancedMesh[]
  private readonly terrain: Terrain
  private time = 0

  static async create(scene: Scene, models: ModelLibrary, places: Place[], streets: StreetNetwork, terrain: Terrain) {
    return new ParrotHunt(scene, await models.load('parrot'), hide(places, streets), terrain)
  }

  private constructor(scene: Scene, model: Group, parrots: Place[], terrain: Terrain) {
    this.parrots = parrots
    this.terrain = terrain
    this.meshes = []
    model.traverse((object) => {
      if (object instanceof Mesh) this.meshes.push(new InstancedMesh(object.geometry, object.material, parrots.length))
    })
    for (const mesh of this.meshes) mesh.frustumCulled = false
    scene.add(...this.meshes)
  }

  /** Returns the parrot the player has just reached. */
  update(seconds: number, player: Player, found: readonly string[]): Place | undefined {
    this.time += seconds
    let reached: Place | undefined
    this.parrots.forEach((parrot, i) => {
      const isFound = found.includes(parrot.name)
      const y = this.terrain.heightAt(parrot.x, parrot.z) + HOVER + Math.sin(this.time * 2 + i) * 0.12
      for (const mesh of this.meshes) placeInstance(mesh, i, parrot.x, y, parrot.z, this.time + i, isFound ? 0 : 1.5)
      if (!isFound && Math.hypot(player.x - parrot.x, player.z - parrot.z) < REACH + player.radius) reached = parrot
    })
    for (const mesh of this.meshes) mesh.instanceMatrix.needsUpdate = true
    return reached
  }
}

/** On the pavement beside each place, never inside a building. */
function hide(places: Place[], streets: StreetNetwork): Place[] {
  return HIDING_PLACES.flatMap((name) => {
    const place = places.find((candidate) => candidate.name === name)
    const street = place && streets.nearest(place.x, place.z, 80, ({ deck }) => !deck)
    return place && street ? [{ ...place, x: street.x, z: street.z }] : []
  })
}
