import { type BufferGeometry, InstancedMesh, type Material, Matrix4, Quaternion, Vector3 } from 'three'

const UP = new Vector3(0, 1, 0)
const matrix = new Matrix4()
const position = new Vector3()
const rotation = new Quaternion()
const scale = new Vector3()

/** Headings turn from east (+x) towards south (+z). */
export function placeInstance(mesh: InstancedMesh, i: number, x: number, y: number, z: number, heading: number, size = 1) {
  mesh.setMatrixAt(
    i,
    matrix.compose(position.set(x, y, z), rotation.setFromAxisAngle(UP, -heading), scale.setScalar(size)),
  )
}

/** One instance for every x, y, z and fourth value in `placements`. */
export function instancesOf(
  geometry: BufferGeometry,
  material: Material,
  placements: Float32Array,
  place: (mesh: InstancedMesh, i: number, x: number, y: number, z: number, value: number) => void,
): InstancedMesh {
  const count = placements.length / 4
  const mesh = new InstancedMesh(geometry, material, count)
  for (let i = 0; i < count; i++) {
    const [x, y, z, value] = placements.subarray(i * 4, i * 4 + 4)
    place(mesh, i, x, y, z, value)
  }
  mesh.computeBoundingSphere()
  return mesh
}
