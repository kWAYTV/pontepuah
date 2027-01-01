import type { StreetKind } from '../../city-format/city.ts'

interface StreetRules {
  /** km/h, on streets without a posted limit. */
  speedLimit: number
  cars: boolean
  /** How likely people are to walk there. */
  footfall: number
  needsPavement?: true
}

/** The city's real scheme: 10 km/h where people have priority and 30 km/h in the rest of the centre. */
export const STREET_RULES: Record<StreetKind, StreetRules> = {
  motorway: { speedLimit: 120, cars: true, footfall: 0 },
  trunk: { speedLimit: 80, cars: true, footfall: 0.5, needsPavement: true },
  primary: { speedLimit: 50, cars: true, footfall: 0.5, needsPavement: true },
  secondary: { speedLimit: 50, cars: true, footfall: 0.5, needsPavement: true },
  tertiary: { speedLimit: 30, cars: true, footfall: 0.6, needsPavement: true },
  residential: { speedLimit: 30, cars: true, footfall: 0.6 },
  service: { speedLimit: 20, cars: true, footfall: 0.1 },
  living: { speedLimit: 10, cars: true, footfall: 1 },
  pedestrian: { speedLimit: 10, cars: false, footfall: 2.5 },
  footway: { speedLimit: 10, cars: false, footfall: 0.8 },
  cycleway: { speedLimit: 20, cars: false, footfall: 0.2 },
  track: { speedLimit: 30, cars: false, footfall: 0 },
  path: { speedLimit: 10, cars: false, footfall: 0.1 },
  steps: { speedLimit: 10, cars: false, footfall: 0.2 },
}
