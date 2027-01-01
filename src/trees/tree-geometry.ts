import { BufferAttribute, BufferGeometry } from 'three'
import type { TreeKind } from '../../city-format/city.ts'
import { seededRandom } from '../geometry/random.ts'
import { SOLID } from './leaf-texture.ts'

type Vector = [x: number, y: number, z: number]

/** How many sprays of leaves trees have, as a share of the richest, and how much larger each is to cover the same. */
const DETAIL = {
  rich: { share: 1, size: 1, trunk: 6 },
  simple: { share: 0.52, size: 1.3, trunk: 5 },
  distant: { share: 0.16, size: 2, trunk: 3 },
}

export type TreeDetail = keyof typeof DETAIL

interface Crown {
  center: Vector
  radius: Vector
  sprays: number
  size: number
}

interface TreeShape {
  trunk: { radius: number; height: number; color: Vector }
  leaves: Vector
  crowns: Crown[]
}

/** Every tree is 1 m tall and scaled to its real height. */
const SHAPES: Record<TreeKind, TreeShape> = {
  broadleaf: {
    trunk: { radius: 0.026, height: 0.6, color: [0.16, 0.125, 0.09] },
    leaves: [0.15, 0.27, 0.06],
    crowns: [
      { center: [0, 0.68, 0], radius: [0.28, 0.27, 0.28], sprays: 46, size: 0.27 },
      { center: [0.12, 0.52, 0.08], radius: [0.2, 0.14, 0.2], sprays: 16, size: 0.24 },
      { center: [-0.12, 0.55, -0.1], radius: [0.2, 0.15, 0.2], sprays: 16, size: 0.24 },
    ],
  },
  eucalyptus: {
    trunk: { radius: 0.012, height: 0.85, color: [0.4, 0.35, 0.28] },
    leaves: [0.16, 0.24, 0.13],
    crowns: [
      { center: [0, 0.84, 0], radius: [0.11, 0.14, 0.11], sprays: 18, size: 0.16 },
      { center: [0.05, 0.64, 0.03], radius: [0.1, 0.12, 0.1], sprays: 14, size: 0.14 },
      { center: [-0.04, 0.47, -0.04], radius: [0.07, 0.08, 0.07], sprays: 7, size: 0.12 },
    ],
  },
  pine: {
    trunk: { radius: 0.017, height: 0.8, color: [0.2, 0.12, 0.08] },
    leaves: [0.07, 0.15, 0.06],
    crowns: [
      { center: [0, 0.86, 0], radius: [0.09, 0.13, 0.09], sprays: 12, size: 0.17 },
      { center: [0, 0.68, 0], radius: [0.17, 0.09, 0.17], sprays: 18, size: 0.18 },
      { center: [0, 0.5, 0], radius: [0.19, 0.07, 0.19], sprays: 14, size: 0.18 },
    ],
  },
}

export function treeGeometry(kind: TreeKind, detail: TreeDetail): BufferGeometry {
  const { trunk, leaves, crowns } = SHAPES[kind]
  const { share, size, trunk: sides } = DETAIL[detail]
  const mesh = new TreeMesh()
  mesh.trunk(trunk.radius, trunk.height, trunk.color, sides)
  crowns.forEach((crown, i) => mesh.crown(crown, Math.max(Math.round(crown.sprays * share), 2), size, leaves, i))
  return mesh.toGeometry()
}

class TreeMesh {
  private readonly positions: number[] = []
  private readonly normals: number[] = []
  private readonly uvs: number[] = []
  private readonly colors: number[] = []

  trunk(radius: number, height: number, color: Vector, sides: number) {
    for (let i = 0; i < sides; i++) {
      const [a, b] = [(i / sides) * Math.PI * 2, ((i + 1) / sides) * Math.PI * 2]
      const ring = (angle: number, y: number, r: number): Vector => [Math.cos(angle) * r, y, Math.sin(angle) * r]
      const corners = [ring(b, 0, radius * 1.25), ring(a, 0, radius * 1.25), ring(a, height, radius * 0.45), ring(b, height, radius * 0.45)]
      const uv = SOLID / 2
      this.quad(corners, corners.map(([x, , z]) => unit([x, 0, z])), [[uv, uv], [uv, uv], [uv, uv], [uv, uv]], corners.map(() => color))
    }
  }

  /** Leaves are lit as if the crown were one soft ball, which hides that they are flat. */
  crown({ center, radius, size }: Crown, sprays: number, scale: number, color: Vector, seed: number) {
    for (let i = 0; i < sprays; i++) {
      const luck = (n: number) => seededRandom(i * 7 + n, seed * 31 + 5)
      const up = 1 - (2 * (i + 0.5)) / sprays
      const turn = i * 2.39996 + luck(0) * 0.6
      const flat = Math.sqrt(1 - up * up)
      const out: Vector = [Math.cos(turn) * flat, up, Math.sin(turn) * flat]
      const depth = 0.72 + luck(1) * 0.32
      const middle = out.map((value, axis) => center[axis] + value * radius[axis] * depth) as Vector
      const facing = unit([out[0] + (luck(2) - 0.5) * 1.1, out[1] + (luck(3) - 0.5) * 1.1, out[2] + (luck(4) - 0.5) * 1.1])
      const side = unit(cross(facing, Math.abs(facing[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]))
      const top = cross(side, facing)
      const half = (size * scale * (0.8 + luck(5) * 0.4)) / 2
      const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(
        ([u, v]) => middle.map((value, axis) => value + (side[axis] * u + top[axis] * v) * half) as Vector,
      )
      const normals = corners.map((corner) => unit([corner[0] - center[0], corner[1] - center[1] + radius[1] * 0.35, corner[2] - center[2]]))
      const tint = 0.85 + luck(6) * 0.3
      const colors = corners.map(([, y]) => color.map((value) => value * tint * (0.5 + Math.min(y, 1) * 0.65)) as Vector)
      const start = SOLID + 0.01
      this.quad(corners, normals, [[start, start], [1, start], [1, 1], [start, 1]], colors)
    }
  }

  toGeometry(): BufferGeometry {
    const geometry = new BufferGeometry()
    const add = (name: string, values: number[], size: number) => geometry.setAttribute(name, new BufferAttribute(Float32Array.from(values), size))
    add('position', this.positions, 3)
    add('normal', this.normals, 3)
    add('uv', this.uvs, 2)
    add('color', this.colors, 3)
    return geometry
  }

  private quad(corners: Vector[], normals: Vector[], uvs: number[][], colors: Vector[]) {
    for (const i of [0, 1, 2, 0, 2, 3]) {
      this.positions.push(...corners[i])
      this.normals.push(...normals[i])
      this.uvs.push(...uvs[i])
      this.colors.push(...colors[i])
    }
  }
}

function cross(a: Vector, b: Vector): Vector {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
}

function unit(vector: Vector): Vector {
  const length = Math.hypot(...vector) || 1
  return vector.map((value) => value / length) as Vector
}
