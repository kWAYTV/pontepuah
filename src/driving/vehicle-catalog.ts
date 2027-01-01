import { PATROL_KINDS, type PatrolKind } from '../../city-format/city.ts'
import shapes from '../../modeling/catalog/vehicles.json'

/** The ones that can be bought. */
export type VehicleForSale = 'car' | 'hatch-small' | 'suv' | 'estate' | 'truck' | 'taxi' | 'van' | 'bus' | 'scooter'
export type VehicleKind = VehicleForSale | PatrolKind

interface Handling {
  /** Metres per second. */
  topSpeed: number
  acceleration: number
  /** Radians. */
  steering: number
  /** How fast sideways sliding stops. */
  grip: number
  /** Euros. Patrol cars are not for sale. */
  price?: number
}

interface Shape {
  length: number
  width: number
  height: number
  wheelRadius: number
  wheels: number[][]
}

export interface VehicleSpec extends Handling, Shape {}

const HANDLING: Record<VehicleKind, Handling> = {
  car: { topSpeed: 42, acceleration: 8.5, steering: 0.62, grip: 7, price: 0 },
  'hatch-small': { topSpeed: 38, acceleration: 7.5, steering: 0.66, grip: 7.5, price: 150 },
  suv: { topSpeed: 43, acceleration: 8.5, steering: 0.58, grip: 6.5, price: 500 },
  estate: { topSpeed: 44, acceleration: 8.5, steering: 0.6, grip: 7, price: 350 },
  truck: { topSpeed: 28, acceleration: 5, steering: 0.55, grip: 5.5, price: 450 },
  scooter: { topSpeed: 9, acceleration: 5, steering: 0.75, grip: 12, price: 0 },
  taxi: { topSpeed: 45, acceleration: 9.5, steering: 0.62, grip: 7.5, price: 400 },
  van: { topSpeed: 34, acceleration: 6.5, steering: 0.56, grip: 6, price: 250 },
  bus: { topSpeed: 25, acceleration: 4, steering: 0.6, grip: 6, price: 900 },
  'police-national': { topSpeed: 50, acceleration: 10, steering: 0.62, grip: 7.5 },
  'police-local': { topSpeed: 48, acceleration: 10, steering: 0.62, grip: 7.5 },
  'guardia-civil': { topSpeed: 50, acceleration: 9.5, steering: 0.58, grip: 7 },
}

export const VEHICLE_KINDS = Object.keys(HANDLING) as VehicleKind[]

export const VEHICLES_FOR_SALE = VEHICLE_KINDS.filter((kind): kind is VehicleForSale => HANDLING[kind].price !== undefined)

export const VEHICLES = Object.fromEntries(
  VEHICLE_KINDS.map((kind) => [kind, { ...HANDLING[kind], ...(shapes as Record<VehicleKind, Shape>)[kind] }]),
) as Record<VehicleKind, VehicleSpec>

export function isPatrol(kind: VehicleKind): kind is PatrolKind {
  return PATROL_KINDS.some((patrol) => patrol === kind)
}
