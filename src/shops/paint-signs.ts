import type { Shop } from './shop.ts'

/** Where a sign is in the shared picture, from 0 to 1. */
export interface SignArea {
  left: number
  top: number
  right: number
  bottom: number
}

const PER_ROW = 4
const WIDTH = 512
const HEIGHT = 64
const MARGIN = 26
const FONTS = [
  '700 $px Arial, sans-serif',
  '600 $px Georgia, serif',
  '700 $px "Trebuchet MS", sans-serif',
  'italic 700 $px Georgia, serif',
  '800 $px "Arial Black", Arial, sans-serif',
]

/** Paints the names of all the shops of a tile in one picture. */
export function paintSigns(shops: Shop[]): { picture: ImageBitmap; areas: SignArea[] } {
  const rows = Math.max(Math.ceil(shops.length / PER_ROW), 1)
  const canvas = new OffscreenCanvas(WIDTH * PER_ROW, HEIGHT * rows)
  const context = canvas.getContext('2d')!
  context.textAlign = 'center'
  context.textBaseline = 'middle'
  const areas = shops.map(({ name, background, letters, seed }, i) => {
    const x = (i % PER_ROW) * WIDTH
    const y = Math.floor(i / PER_ROW) * HEIGHT
    context.fillStyle = background
    context.fillRect(x, y, WIDTH, HEIGHT)
    context.fillStyle = letters
    context.font = FONTS[seed % FONTS.length].replace('$', '42')
    const fits = Math.min((WIDTH - MARGIN * 2) / context.measureText(name).width, 1)
    context.font = FONTS[seed % FONTS.length].replace('$', String(Math.max(Math.floor(42 * fits), 20)))
    context.fillText(name, x + WIDTH / 2, y + HEIGHT * 0.54, WIDTH - MARGIN)
    return {
      left: (x + 2) / canvas.width,
      top: (y + 2) / canvas.height,
      right: (x + WIDTH - 2) / canvas.width,
      bottom: (y + HEIGHT - 2) / canvas.height,
    }
  })
  return { picture: canvas.transferToImageBitmap(), areas }
}
