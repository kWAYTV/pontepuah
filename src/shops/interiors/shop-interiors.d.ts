import type { DataArrayTexture } from 'three'

export const TRADES: string[]
export const LAYERS: { walls: number; window: number; floor: number; count: number }
/** What stands in the shops, by trade: walls, furniture and window displays, one layer each. */
export function getShopInteriors(): DataArrayTexture
