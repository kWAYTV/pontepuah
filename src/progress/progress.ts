import type { VehicleKind } from '../driving/vehicle-catalog.ts'

const KEY = 'pontepuah'

interface SavedProgress {
  x: number
  z: number
  euros: number
  parrots: string[]
  vehicles: VehicleKind[]
  /** Seconds. */
  bestLap?: number
}

/** What the player has achieved. It stays in their browser. */
export class Progress {
  private readonly saved: SavedProgress

  constructor(start: { x: number; z: number }) {
    this.saved = { ...start, euros: 0, parrots: [], vehicles: ['car', 'scooter'], ...read() }
  }

  get position(): { x: number; z: number } {
    return { x: this.saved.x, z: this.saved.z }
  }

  get euros(): number {
    return this.saved.euros
  }

  get bestLap(): number | undefined {
    return this.saved.bestLap
  }

  get parrots(): readonly string[] {
    return this.saved.parrots
  }

  owns(kind: VehicleKind): boolean {
    return this.saved.vehicles.includes(kind)
  }

  earn(euros: number) {
    this.saved.euros += euros
    this.save()
  }

  /** Returns false when there isn't enough money. */
  buy(kind: VehicleKind, price: number): boolean {
    if (this.saved.euros < price) return false
    this.saved.euros -= price
    this.saved.vehicles.push(kind)
    this.save()
    return true
  }

  findParrot(name: string) {
    if (!this.saved.parrots.includes(name)) this.saved.parrots.push(name)
    this.save()
  }

  /** Returns whether it is a new record. */
  finishLap(seconds: number): boolean {
    const isRecord = seconds < (this.saved.bestLap ?? Infinity)
    if (isRecord) this.saved.bestLap = seconds
    this.save()
    return isRecord
  }

  rememberPosition(x: number, z: number) {
    this.saved.x = Math.round(x)
    this.saved.z = Math.round(z)
    this.save()
  }

  private save() {
    try {
      localStorage.setItem(KEY, JSON.stringify(this.saved))
    } catch {
      // Private browsing can refuse storage. The game still works, it just forgets.
    }
  }
}

function read(): Partial<SavedProgress> {
  try {
    return JSON.parse(localStorage.getItem(KEY) ?? '{}')
  } catch {
    return {}
  }
}
