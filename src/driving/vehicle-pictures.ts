import { Color, DirectionalLight, HemisphereLight, Mesh, MeshLambertMaterial, PerspectiveCamera, Scene, WebGLRenderer } from 'three'
import type { ModelLibrary } from '../models/model-library.ts'
import { paintFor } from './paint.ts'
import { VEHICLES, VEHICLES_FOR_SALE, type VehicleForSale } from './vehicle-catalog.ts'

const SIZE = { width: 320, height: 200 }
const FROM = { along: 0.8, up: 0.42, aside: 0.75 }
const FIELD_OF_VIEW = 24

/** A photo of each vehicle for sale, taken with a renderer that is thrown away afterwards. */
export async function photographVehicles(models: ModelLibrary): Promise<Record<VehicleForSale, string>> {
  const loaded = await Promise.all(VEHICLES_FOR_SALE.map(async (kind) => [kind, await models.load(kind)] as const))
  const renderer = new WebGLRenderer({ alpha: true, antialias: true })
  renderer.setSize(SIZE.width, SIZE.height)
  const scene = new Scene()
  const sun = new DirectionalLight(0xfff4e0, 3)
  sun.position.set(3, 6, 5)
  scene.add(new HemisphereLight(0xdfeaf5, 0x6c6a66, 2.2), sun)
  const camera = new PerspectiveCamera(FIELD_OF_VIEW, SIZE.width / SIZE.height, 0.1, 100)
  const pictures = loaded.map(([kind, model]) => {
    const parts = partsOf(kind, model)
    scene.add(...parts)
    aim(camera, kind)
    renderer.render(scene, camera)
    scene.remove(...parts)
    return [kind, renderer.domElement.toDataURL('image/png')]
  })
  renderer.dispose()
  renderer.forceContextLoss()
  return Object.fromEntries(pictures)
}

/** Wheels are modelled once and repeated. */
function partsOf(kind: VehicleForSale, model: Awaited<ReturnType<ModelLibrary['load']>>): Mesh[] {
  const parts: Mesh[] = []
  model.traverse((object) => {
    if (!(object instanceof Mesh)) return
    const color = new Color(object.name === 'paint' ? paintFor(kind) : 0xffffff)
    const material = new MeshLambertMaterial({ vertexColors: true, color })
    const places = object.name === 'wheel' ? VEHICLES[kind].wheels : [[0, 0, 0]]
    for (const [x, y, z] of places) {
      const part = new Mesh(object.geometry, material)
      part.position.set(x, y, z)
      parts.push(part)
    }
  })
  return parts
}

function aim(camera: PerspectiveCamera, kind: VehicleForSale) {
  const { length, width, height } = VEHICLES[kind]
  const radius = Math.hypot(length, width, height) / 2
  const distance = (radius * 0.82) / Math.sin(((FIELD_OF_VIEW / 2) * Math.PI) / 180)
  const reach = distance / Math.hypot(FROM.along, FROM.up, FROM.aside)
  camera.position.set(FROM.along * reach, height / 2 + FROM.up * reach, FROM.aside * reach)
  camera.lookAt(0, height / 2, 0)
}
