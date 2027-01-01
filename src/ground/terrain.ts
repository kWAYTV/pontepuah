import { HALF_SIZE, UNITS_PER_METRE, WATER_LEVEL, tileIndex, tileOrigin } from '../../city-format/area.ts'
import type { HorizonFile } from '../../city-format/city.ts'
import { fromSteps } from '../../city-format/steps.ts'
import { type HeightPatch, heightInPatch } from './height-patch.ts'

/** Height of the ground anywhere: exact on loaded tiles and approximate elsewhere. */
export class Terrain {
  readonly horizon: Float32Array
  readonly horizonPerSide: number
  private readonly patches = new Map<string, HeightPatch>()

  constructor({ perSide, heights }: HorizonFile) {
    this.horizonPerSide = perSide
    this.horizon = Float32Array.from(fromSteps(heights, 1), (height) => height / UNITS_PER_METRE)
  }

  addPatch(column: number, row: number, patch: HeightPatch) {
    this.patches.set(`${column}-${row}`, patch)
  }

  removePatch(column: number, row: number) {
    this.patches.delete(`${column}-${row}`)
  }

  isLoaded(x: number, z: number): boolean {
    return this.patches.has(`${tileIndex(x)}-${tileIndex(z)}`)
  }

  heightAt(x: number, z: number): number {
    const column = tileIndex(x)
    const row = tileIndex(z)
    const patch = this.patches.get(`${column}-${row}`)
    return patch ? heightInPatch(patch, x - tileOrigin(column), z - tileOrigin(row)) : this.horizonHeight(x, z)
  }

  isWater(x: number, z: number): boolean {
    return this.heightAt(x, z) < WATER_LEVEL
  }

  private horizonHeight(x: number, z: number): number {
    const last = this.horizonPerSide - 1
    const cell = (HALF_SIZE * 2) / last
    const column = Math.min(Math.max(Math.round((x + HALF_SIZE) / cell), 0), last)
    const row = Math.min(Math.max(Math.round((z + HALF_SIZE) / cell), 0), last)
    return this.horizon[row * this.horizonPerSide + column]
  }
}

