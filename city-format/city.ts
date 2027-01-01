/**
 * The files the city data build writes and the game reads.
 * Every `path` and `ring` holds x, z pairs in decimetres: the first pair is absolute, the rest are steps.
 */
export type StreetKind =
  | 'motorway'
  | 'trunk'
  | 'primary'
  | 'secondary'
  | 'tertiary'
  | 'residential'
  | 'service'
  | 'living'
  | 'pedestrian'
  | 'footway'
  | 'cycleway'
  | 'track'
  | 'path'
  | 'steps'

/** What the ground is laid with, from the most common. */
export const SURFACE_KINDS = ['asphalt', 'tiles', 'slabs', 'sett', 'concrete', 'gravel', 'earth', 'wood'] as const

export type SurfaceKind = (typeof SURFACE_KINDS)[number]

export interface StreetRecord {
  /** Junction indexes. */
  from: number
  to: number
  kind: StreetKind
  /** Decimetres. */
  width: number
  /** Index in `names`, or -1. */
  name: number
  oneway?: 1
  /** Part of a roundabout, where whoever is inside goes first. */
  roundabout?: 1
  /** The posted limit in km/h, where the map knows it. */
  limit?: number
  /** Asphalt when missing. */
  surface?: SurfaceKind
  /** Width of the pavement on the left and on the right, in decimetres. */
  sidewalks?: [left: number, right: number]
  /** Tiles when missing. */
  sidewalkSurface?: SurfaceKind
  path: number[]
  /** Height of each point of a bridge, in decimetres. */
  deck?: number[]
  /** A street on top of a retaining wall, which is built like a bridge without space below. */
  embankment?: 1
  /** Metres along the bridge and height of the ground for each pier, both in decimetres. */
  piers?: number[]
  /** Stretches without railing: 0 for the left or 1 for the right, start and end, in decimetres along the bridge. */
  railGaps?: number[]
}

export interface StreetsFile {
  names: string[]
  streets: StreetRecord[]
  /** x, z and the heading of the street in degrees, and its width in decimetres. */
  crossings: number[]
}

export type LandKind =
  | 'urban'
  | 'industrial'
  | 'plaza'
  | 'parking'
  | 'grass'
  | 'garden'
  | 'forest'
  | 'scrub'
  | 'farmland'
  | 'pitch'
  | 'playground'
  | 'cemetery'
  | 'sand'
  | 'marsh'
  | 'water'
  | 'stream'

export interface LandRecord {
  kind: LandKind
  /** Only for squares. */
  surface?: SurfaceKind
  ring: number[]
}

export interface LandFile {
  areas: LandRecord[]
  /** The ría and the tidal Lérez. */
  sea: number[]
}

export type PlaceKind = 'landmark' | 'culture' | 'food' | 'shop' | 'hotel' | 'service' | 'square' | 'park' | 'sport'

export interface PlaceRecord {
  name: string
  kind: PlaceKind
  /** Decimetres. */
  x: number
  z: number
}

export type BuildingStyle = 'granite' | 'house' | 'render' | 'brick' | 'modern' | 'office' | 'industrial'

export type WallMaterial = 'granite' | 'plaster' | 'brick' | 'tile' | 'panels' | 'glass'

export type FloorKind =
  | 'arches' | 'balconies' | 'bay-gallery' | 'blank' | 'columns' | 'doors' | 'gallery' | 'garage' | 'glass' | 'long-balcony'
  | 'ribbon' | 'shop' | 'tall-windows' | 'terrace' | 'windows'

/** What a real facade looks like, for the buildings someone has described from a photo. */
export interface FacadeRecord {
  material: WallMaterial
  /** Color of the window frames, as in `#f2f2f0`. */
  frame: string
  /** Windows across the widest front. */
  bays: number
  /** From the ground up. */
  floors: FloorKind[]
  top: 'eaves' | 'cornice' | 'balustrade' | 'setback'
}

export interface BuildingRecord {
  style: BuildingStyle
  floors: number
  /** From the ground to the top of the walls, in decimetres. */
  height: number
  /** Four bits each for red, green and blue, as in `c97`. Missing when nobody has photographed the building. */
  wall?: string
  roof: string
  tiled?: 1
  facade?: FacadeRecord
  /** Walls of the outer ring that stand against another building. */
  blind?: number[]
  /** Walls of the outer ring that a street goes through, so they have no ground floor. */
  passages?: number[]
  /** Outer ring, then courtyards. */
  rings: number[][]
}

export type TreeKind = 'broadleaf' | 'eucalyptus' | 'pine'

export type BarrierKind = 'wall' | 'fence' | 'hedge' | 'railing'

export interface BarrierRecord {
  kind: BarrierKind
  /** Decimetres. */
  height: number
  path: number[]
}

export type Trade =
  | 'bank' | 'bar' | 'beauty' | 'books' | 'cafe' | 'club' | 'electronics' | 'fashion' | 'flowers' | 'food' | 'home' | 'hotel'
  | 'laundry' | 'office' | 'optician' | 'other' | 'pharmacy' | 'restaurant' | 'sport'

export interface ShopfrontRecord {
  name: string
  trade: Trade
  /** Middle of the front at the foot of the wall, in decimetres from the tile's corner. */
  x: number
  z: number
  /** Degrees: 0 faces east, 90 faces south. */
  heading: number
  /** Decimetres. */
  width: number
  /** Real colors of the sign, where known. */
  background?: string
  letters?: string
}

/** Small things in the street, named like their models. */
export const FURNITURE_KINDS = [
  'bench', 'bike-rack', 'bin', 'bollard', 'bus-stop', 'bust', 'cafe-table', 'cruceiro', 'fountain', 'horreo',
  'modern-sculpture', 'parasol', 'pharmacy-cross', 'recycling', 'statue', 'stele', 'street-lamp',
  'traffic-light',
] as const

export type FurnitureKind = (typeof FURNITURE_KINDS)[number]

/** The cars of each police force. */
export const PATROL_KINDS = ['police-national', 'police-local', 'guardia-civil'] as const
export type PatrolKind = (typeof PATROL_KINDS)[number]

/** Whose car it is. */
export const PARKED_KINDS = ['everyday', ...PATROL_KINDS] as const
export type ParkedKind = (typeof PARKED_KINDS)[number]

export interface TileFile {
  /** Decimetres, row by row from the north-west, each as the step from the previous one. */
  heights: number[]
  buildings: BuildingRecord[]
  barriers: BarrierRecord[]
  shopfronts: ShopfrontRecord[]
  /** x, z (decimetres from the tile's corner) and height (decimetres) of each tree. */
  trees: Partial<Record<TreeKind, number[]>>
  /** x, z (decimetres from the tile's corner) and heading (degrees) of each piece. */
  furniture: Partial<Record<FurnitureKind, number[]>>
  /** x, z (decimetres from the tile's corner) and heading (degrees) of each parked car. */
  parked: Partial<Record<ParkedKind, number[]>>
}

/** Coarse terrain of the whole area, for the horizon. Same order and units as a tile's heights. */
export interface HorizonFile {
  perSide: number
  heights: number[]
}

export type Corner = [x: number, z: number, y: number]

export interface LandmarkRecord {
  /** Also the name of its model. */
  id: string
  /** Metres. */
  x: number
  y: number
  z: number
  walls: [x: number, z: number][][]
  /** Degrees: 0 is east and 90 is south. */
  heading?: number
  /** Triangles people can walk on, each corner as x, z and metres above `y`. */
  floors?: Corner[][]
  /** Edges people can't cross, as x, z and the height of the floor above `y` at each end. */
  rails?: Corner[][]
  /** Walls and furniture inside, as x and z of both ends and the metres above `y` where each starts and ends. */
  partitions?: [ax: number, az: number, bx: number, bz: number, bottom: number, top: number][]
  /** The rooms people can go into, with the colour of their light. The door to them is where the landmark stands. */
  rooms?: { ring: [x: number, z: number][]; floor: number; ceiling: number; light: [red: number, green: number, blue: number] }[]
  /** A room below the street, where the ground is open. Its ring is convex. */
  cellar?: [x: number, z: number][]
  /** Who spends the night there: x, z, metres above `y`, and degrees like `heading`. */
  patrons?: [x: number, z: number, height: number, heading: number][]
  /** How tall its walls are, in metres. */
  height?: number
}
