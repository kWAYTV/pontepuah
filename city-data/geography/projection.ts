/** ETRS89 / UTM zone 29N (EPSG:25829), the Cadastre's own projection, moved so A Peregrina is the origin. */
const SEMI_MAJOR_AXIS = 6378137
const FLATTENING = 1 / 298.257222101
const SCALE = 0.9996
const FALSE_EASTING = 500000
const CENTRAL_MERIDIAN = radians(-9)

const n = FLATTENING / (2 - FLATTENING)
const RECTIFYING_RADIUS = (SEMI_MAJOR_AXIS / (1 + n)) * (1 + n ** 2 / 4 + n ** 4 / 64)
const ALPHA = [n / 2 - (2 * n ** 2) / 3 + (5 * n ** 3) / 16, (13 * n ** 2) / 48 - (3 * n ** 3) / 5, (61 * n ** 3) / 240]
const BETA = [n / 2 - (2 * n ** 2) / 3 + (37 * n ** 3) / 96, n ** 2 / 48 + n ** 3 / 15, (17 * n ** 3) / 480]
const DELTA = [2 * n - (2 * n ** 2) / 3 - 2 * n ** 3, (7 * n ** 2) / 3 - (8 * n ** 3) / 5, (56 * n ** 3) / 15]

export interface Point {
  x: number
  z: number
}

export interface LatLon {
  lat: number
  lon: number
}

const ORIGIN = project({ lat: 42.43096, lon: -8.64434 })

export function fromUtm(easting: number, northing: number): Point {
  return { x: easting - ORIGIN.easting, z: ORIGIN.northing - northing }
}

export function toUtm({ x, z }: Point) {
  return { easting: ORIGIN.easting + x, northing: ORIGIN.northing - z }
}

export function fromLatLon(position: LatLon): Point {
  const { easting, northing } = project(position)
  return fromUtm(easting, northing)
}

export function toLatLon({ x, z }: Point): LatLon {
  const xi = (ORIGIN.northing - z) / (SCALE * RECTIFYING_RADIUS)
  const eta = (ORIGIN.easting + x - FALSE_EASTING) / (SCALE * RECTIFYING_RADIUS)
  let xiPrime = xi
  let etaPrime = eta
  BETA.forEach((beta, i) => {
    const k = 2 * (i + 1)
    xiPrime -= beta * Math.sin(k * xi) * Math.cosh(k * eta)
    etaPrime -= beta * Math.cos(k * xi) * Math.sinh(k * eta)
  })
  const chi = Math.asin(Math.sin(xiPrime) / Math.cosh(etaPrime))
  const lat = DELTA.reduce((sum, delta, i) => sum + delta * Math.sin(2 * (i + 1) * chi), chi)
  const lon = CENTRAL_MERIDIAN + Math.atan2(Math.sinh(etaPrime), Math.cos(xiPrime))
  return { lat: degrees(lat), lon: degrees(lon) }
}

function project({ lat, lon }: LatLon) {
  const phi = radians(lat)
  const lambda = radians(lon) - CENTRAL_MERIDIAN
  const e = (2 * Math.sqrt(n)) / (1 + n)
  const t = Math.sinh(Math.atanh(Math.sin(phi)) - e * Math.atanh(e * Math.sin(phi)))
  const xiPrime = Math.atan2(t, Math.cos(lambda))
  const etaPrime = Math.atanh(Math.sin(lambda) / Math.sqrt(1 + t * t))
  let xi = xiPrime
  let eta = etaPrime
  ALPHA.forEach((alpha, i) => {
    const k = 2 * (i + 1)
    xi += alpha * Math.sin(k * xiPrime) * Math.cosh(k * etaPrime)
    eta += alpha * Math.cos(k * xiPrime) * Math.sinh(k * etaPrime)
  })
  return {
    easting: FALSE_EASTING + SCALE * RECTIFYING_RADIUS * eta,
    northing: SCALE * RECTIFYING_RADIUS * xi,
  }
}

function radians(value: number): number {
  return (value * Math.PI) / 180
}

function degrees(value: number): number {
  return (value * 180) / Math.PI
}
