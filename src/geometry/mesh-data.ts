import { BufferAttribute, BufferGeometry } from 'three'

type VertexArray = Float32Array | Uint8Array | Int8Array

interface VertexData {
  array: VertexArray
  size: number
  normalized?: boolean
}

/** Geometry in a form that a worker can hand over without copying. */
export interface MeshData {
  vertices: Record<string, VertexData>
  index: Uint32Array
}

export function toGeometry({ vertices, index }: MeshData): BufferGeometry {
  const geometry = new BufferGeometry()
  for (const [name, { array, size, normalized }] of Object.entries(vertices)) {
    geometry.setAttribute(name, new BufferAttribute(array, size, normalized))
  }
  geometry.setIndex(new BufferAttribute(index, 1))
  geometry.computeBoundingSphere()
  return geometry
}

export function buffersOf({ vertices, index }: MeshData): ArrayBuffer[] {
  return [...Object.values(vertices).map(({ array }) => array.buffer as ArrayBuffer), index.buffer as ArrayBuffer]
}
