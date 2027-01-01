import type { Cellars } from '../landmarks/cellars.ts'
import type { LandmarkFloors } from '../landmarks/landmark-floors.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import type { Terrain } from './terrain.ts'

/** How high a step people and wheels can climb. */
const STEP = 0.6

/** What holds things up: the ground, a bridge, or the terrace of a landmark. */
export class Footing {
  private readonly terrain: Terrain
  private readonly streets: StreetNetwork
  private readonly floors: LandmarkFloors
  private readonly cellars: Cellars

  constructor(terrain: Terrain, streets: StreetNetwork, floors: LandmarkFloors, cellars: Cellars) {
    this.terrain = terrain
    this.streets = streets
    this.floors = floors
    this.cellars = cellars
  }

  heightAt(x: number, z: number, y: number): number {
    const floor = this.floors.heightAt(x, z, y)
    if (floor !== undefined && this.cellars.has(x, z)) return floor
    const ground = Math.max(this.terrain.heightAt(x, z), floor ?? -Infinity)
    return Math.max(ground, this.streets.deckHeight(x, z, Math.max(y, ground) + STEP) ?? -Infinity)
  }

  isWater(x: number, z: number, y: number): boolean {
    return this.terrain.isWater(x, z) && this.streets.deckHeight(x, z, y + STEP) === undefined
  }
}
