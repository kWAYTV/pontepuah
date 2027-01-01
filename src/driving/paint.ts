import { pick } from '../geometry/random.ts'
import type { VehicleKind } from './vehicle-catalog.ts'

const EVERYDAY_COLORS = [0xe9e9e6, 0xe9e9e6, 0x9aa0a4, 0x3a3d42, 0x17181b, 0x8c1c24, 0x274b7a, 0x5d6a53, 0xc7b89a]

const LIVERIES: Partial<Record<VehicleKind, number>> = {
  taxi: 0xf2f2ee,
  bus: 0x9d1f33,
  scooter: 0x22a06b,
  'police-national': 0xf4f5f6,
  'police-local': 0xf4f5f6,
  'guardia-civil': 0xf4f5f6,
}

export function paintFor(kind: VehicleKind): number {
  return LIVERIES[kind] ?? pick(EVERYDAY_COLORS)
}
