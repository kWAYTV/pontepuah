import { DoubleSide, MeshLambertMaterial, SRGBColorSpace, Texture } from 'three'
import type { Daylight } from '../sky/daylight.ts'
import { getShopInteriors, LAYERS } from './interiors/shop-interiors.js'
import { SHOP_COLOR, SHOP_FRAGMENT_DECLARATIONS, SHOP_GLOW, SHOP_VERTEX, SHOP_VERTEX_DECLARATIONS } from './shop-shader.ts'

/** Each tile has its own signs, and all share the same interiors. */
export class ShopMaterial extends MeshLambertMaterial {
  private readonly signs: Texture

  constructor(picture: ImageBitmap, daylight: Daylight, anisotropy: number) {
    super({ side: DoubleSide })
    this.signs = new Texture(picture)
    this.signs.colorSpace = SRGBColorSpace
    this.signs.flipY = false
    this.signs.anisotropy = anisotropy
    this.signs.needsUpdate = true
    this.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, {
        signMap: { value: this.signs },
        interiorMap: { value: getShopInteriors() },
        night: daylight.night,
        horizonColor: daylight.horizonColor,
        skyColor: daylight.skyColor,
      })
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>\n${SHOP_VERTEX_DECLARATIONS}`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>\n${SHOP_VERTEX}`)
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>\n${SHOP_FRAGMENT_DECLARATIONS}`)
        .replace('#include <map_fragment>', SHOP_COLOR)
        .replace('#include <emissivemap_fragment>', SHOP_GLOW)
    }
    this.defines = { WINDOW_LAYER: `${LAYERS.window}.0`, FLOOR_LAYER: `${LAYERS.floor}.0` }
  }

  override dispose() {
    this.signs.dispose()
    ;(this.signs.image as ImageBitmap).close()
    super.dispose()
  }
}
