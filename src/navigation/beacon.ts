import { AdditiveBlending, CylinderGeometry, DoubleSide, Mesh, ShaderMaterial, Color } from 'three'
import type { Terrain } from '../ground/terrain.ts'
import type { Destination } from './guide.ts'

const HEIGHT = 60

/** A column of light over the destination, visible above the roofs. */
export class Beacon extends Mesh<CylinderGeometry, ShaderMaterial> {
  private readonly terrain: Terrain

  constructor(terrain: Terrain) {
    super(
      new CylinderGeometry(1, 1, HEIGHT, 24, 1, true).translate(0, HEIGHT / 2, 0),
      new ShaderMaterial({
        transparent: true,
        depthWrite: false,
        side: DoubleSide,
        blending: AdditiveBlending,
        uniforms: { color: { value: new Color(0xf2b632) } },
        vertexShader: /* glsl */ `
          varying float vHeight;
          void main() {
            vHeight = position.y / ${HEIGHT.toFixed(1)};
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }`,
        fragmentShader: /* glsl */ `
          uniform vec3 color;
          varying float vHeight;
          void main() {
            gl_FragColor = vec4(color, 0.5 * pow(1.0 - vHeight, 3.0));
          }`,
      }),
    )
    this.terrain = terrain
    this.renderOrder = 2
    this.visible = false
  }

  show(destination: Destination | undefined, radius: number) {
    this.visible = destination !== undefined
    if (!destination) return
    this.position.set(destination.x, this.terrain.heightAt(destination.x, destination.z), destination.z)
    this.scale.set(radius, 1, radius)
  }
}
