import type { TreeDetail } from '../trees/tree-geometry.ts'

export interface Quality {
  reach: number
  surfacePixels: number
  shadowPixels: number
  highestPixelRatio: number
  viewDistance: number
  /** How far away furniture, railings and statues are drawn. */
  detailDistance: number
  people: number
  peoplePicture: 'large' | 'small'
  cars: number
  detailedParkedCars: number
  raindrops: number
  workers: number
  minimapPixels: number
  trees: TreeDetail
}

export type QualityLevel = 'low' | 'medium' | 'high'

export const QUALITY: Record<QualityLevel, Quality> = {
  low: {
    reach: 2,
    surfacePixels: 512,
    shadowPixels: 0,
    highestPixelRatio: 1.25,
    viewDistance: 620,
    detailDistance: 60,
    people: 22,
    peoplePicture: 'small',
    cars: 12,
    detailedParkedCars: 8,
    raindrops: 500,
    workers: 1,
    minimapPixels: 2048,
    trees: 'simple',
  },
  medium: {
    reach: 2,
    surfacePixels: 1024,
    shadowPixels: 1024,
    highestPixelRatio: 1.5,
    viewDistance: 700,
    detailDistance: 90,
    people: 36,
    peoplePicture: 'small',
    cars: 20,
    detailedParkedCars: 10,
    raindrops: 900,
    workers: 2,
    minimapPixels: 2048,
    trees: 'simple',
  },
  high: {
    reach: 3,
    surfacePixels: 1024,
    shadowPixels: 2048,
    highestPixelRatio: 2,
    viewDistance: 1000,
    detailDistance: 200,
    people: 80,
    peoplePicture: 'large',
    cars: 36,
    detailedParkedCars: 26,
    raindrops: 1800,
    workers: 3,
    minimapPixels: 4096,
    trees: 'rich',
  },
}

export function suggestQuality(): QualityLevel {
  const isTouch = matchMedia('(pointer: coarse)').matches
  const cores = navigator.hardwareConcurrency || 4
  if (isTouch) return cores >= 6 ? 'medium' : 'low'
  return cores >= 8 ? 'high' : 'medium'
}
