import type { MeshData } from '../geometry/mesh-data.ts'
import type { SignArea } from './paint-signs.ts'
import type { Shop } from './shop.ts'
import { ShopMesh } from './shop-mesh.ts'

const WINDOW_HEIGHT = 2.62
const SIGN_HEIGHT = 0.55
const SIGN_DEPTH = 0.16
const FRONT = 0.07
const FOOT = 0.4
const WIDEST = 6.5
const SIDE_GAP = 0.12
const AWNING = { top: 2.6, bottom: 2.15, depth: 1.25, valance: 0.22 }

/** The windows, signs and awnings of every shop of a tile. */
export function buildShops(shops: Shop[], signs: SignArea[]): MeshData {
  const mesh = new ShopMesh()
  shops.forEach((shop, i) => {
    const half = Math.min(shop.width, WIDEST) / 2 - SIDE_GAP
    const at = (across: number, up: number, depth: number) => mesh.pointOf(shop, across, up, depth)
    const facing = [shop.normal[0], 0, shop.normal[1]]
    mesh.window([at(-half, -FOOT, FRONT), at(half, -FOOT, FRONT), at(half, WINDOW_HEIGHT, FRONT), at(-half, WINDOW_HEIGHT, FRONT)], facing, {
      width: half * 2,
      foot: -FOOT,
      top: WINDOW_HEIGHT,
      shop,
    })
    addSign(mesh, shop, half, signs[i])
    if (shop.awning) addAwning(mesh, shop, half, shop.awning)
  })
  return mesh.toMeshData()
}

function addSign(mesh: ShopMesh, shop: Shop, half: number, area: SignArea) {
  const [bottom, top] = [WINDOW_HEIGHT, WINDOW_HEIGHT + SIGN_HEIGHT]
  const at = (across: number, up: number, depth: number) => mesh.pointOf(shop, across, up, depth)
  const [nx, nz] = shop.normal
  const right = [nz, 0, -nx]
  mesh.sign([at(-half, bottom, SIGN_DEPTH), at(half, bottom, SIGN_DEPTH), at(half, top, SIGN_DEPTH), at(-half, top, SIGN_DEPTH)], [nx, 0, nz], area)
  mesh.solid([at(-half, top, SIGN_DEPTH), at(half, top, SIGN_DEPTH), at(half, top, 0), at(-half, top, 0)], [0, 1, 0], shop.background)
  mesh.solid([at(-half, bottom, 0), at(half, bottom, 0), at(half, bottom, SIGN_DEPTH), at(-half, bottom, SIGN_DEPTH)], [0, -1, 0], shop.background)
  mesh.solid([at(half, bottom, SIGN_DEPTH), at(half, bottom, 0), at(half, top, 0), at(half, top, SIGN_DEPTH)], right, shop.background)
  const left = right.map((value) => -value)
  mesh.solid([at(-half, bottom, 0), at(-half, bottom, SIGN_DEPTH), at(-half, top, SIGN_DEPTH), at(-half, top, 0)], left, shop.background)
}

function addAwning(mesh: ShopMesh, shop: Shop, half: number, color: string) {
  const { top, bottom, depth, valance } = AWNING
  const at = (across: number, up: number, out: number) => mesh.pointOf(shop, across, up, out)
  const slope = Math.hypot(depth, top - bottom)
  const [up, out] = [depth / slope, (top - bottom) / slope]
  const normal = [shop.normal[0] * out, up, shop.normal[1] * out]
  mesh.solid([at(-half, bottom, depth), at(half, bottom, depth), at(half, top, SIGN_DEPTH), at(-half, top, SIGN_DEPTH)], normal, color)
  const facing = [shop.normal[0], 0, shop.normal[1]]
  mesh.solid([at(-half, bottom - valance, depth), at(half, bottom - valance, depth), at(half, bottom, depth), at(-half, bottom, depth)], facing, color)
}
