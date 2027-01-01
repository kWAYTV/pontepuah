import { BufferAttribute, BufferGeometry } from 'three'

type Section = [x: number, y: number][]

const HALF_WIDTH = 0.88
const BODY: Section = [[-2.08, 0.28], [2.08, 0.28], [2.1, 0.68], [1.1, 0.9], [-2.02, 0.95]]
const CABIN: Section = [[-1.95, 0.93], [0.98, 0.88], [0.3, 1.42], [-1.4, 1.42]]
const ROOF: Section = [[-1.4, 1.41], [0.3, 1.41], [0.26, 1.46], [-1.36, 1.46]]

/** A car as it looks from across the street. White takes the color of each car's paint. */
export function distantCarGeometry(): BufferGeometry {
  const positions: number[] = []
  const colors: number[] = []
  const triangle = (points: number[][], shade: number) => {
    positions.push(...points.flat())
    for (let i = 0; i < 3; i++) colors.push(shade, shade, shade)
  }
  const extrude = (section: Section, half: number, shade: number) => {
    section.forEach(([ax, ay], i) => {
      const [bx, by] = section[(i + 1) % section.length]
      triangle([[ax, ay, half], [ax, ay, -half], [bx, by, -half]], shade)
      triangle([[ax, ay, half], [bx, by, -half], [bx, by, half]], shade)
    })
    for (let i = 1; i < section.length - 1; i++) {
      const [a, b, c] = [section[0], section[i], section[i + 1]]
      triangle([[...a, half], [...b, half], [...c, half]], shade)
      triangle([[...a, -half], [...c, -half], [...b, -half]], shade)
    }
  }
  extrude(BODY, HALF_WIDTH, 1)
  extrude(CABIN, HALF_WIDTH * 0.86, 0.05)
  extrude(ROOF, HALF_WIDTH * 0.84, 1)
  for (const x of [-1.28, 1.3]) extrude(wheel(x), HALF_WIDTH + 0.01, 0.025)
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new BufferAttribute(Float32Array.from(positions), 3))
  geometry.setAttribute('color', new BufferAttribute(Float32Array.from(colors), 3))
  geometry.computeVertexNormals()
  return geometry
}

function wheel(x: number): Section {
  return Array.from({ length: 6 }, (_, i) => {
    const angle = (i / 6) * Math.PI * 2
    return [x + Math.cos(angle) * 0.32, 0.32 + Math.sin(angle) * 0.32]
  })
}
