import { HALF_SIZE } from '../../city-format/area.ts'
import { element } from '../interface/element.ts'
import type { JobBoard } from '../jobs/job-board.ts'
import { paintJobSign } from '../jobs/job-sign.ts'
import { text } from '../language/text.ts'
import type { Guide } from '../navigation/guide.ts'
import type { Player } from '../player/player.ts'
import { MAP_ROUTE, MAP_WATER } from './map-colors.ts'
import { type MapPainter, paintPlayer, paintRoute } from './map-painter.ts'

const SIZE = 168
const SECONDS_BETWEEN_PAINTS = 1 / 20
const METRES_ACROSS_WALKING = 230
const METRES_ACROSS_DRIVING = 380
const SIGN_RADIUS = 9

/** A round map that turns with the player. Pressing it opens the full map. */
export class Minimap {
  readonly button: HTMLButtonElement
  private readonly context: CanvasRenderingContext2D
  private readonly city: HTMLCanvasElement
  private readonly pixelRatio = Math.min(devicePixelRatio, 2)
  private metresAcross = METRES_ACROSS_WALKING
  private sincePaint = 0

  constructor(painter: MapPainter, cityPixels: number, onOpen: () => void) {
    const canvas = element('canvas', { width: SIZE * this.pixelRatio, height: SIZE * this.pixelRatio })
    this.button = element('button', { className: 'minimap', onclick: onOpen, ariaLabel: text('map') }, canvas)
    this.context = canvas.getContext('2d')!
    this.city = paintCity(painter, cityPixels)
  }

  update(seconds: number, player: Player, yaw: number, { route, destination }: Guide, board: JobBoard) {
    this.sincePaint += seconds
    if (this.sincePaint < SECONDS_BETWEEN_PAINTS) return
    const wanted = player.vehicle ? METRES_ACROSS_DRIVING : METRES_ACROSS_WALKING
    this.metresAcross += (wanted - this.metresAcross) * Math.min(this.sincePaint * 2, 1)
    this.sincePaint = 0

    const { context } = this
    const pixels = context.canvas.width
    const scale = pixels / this.metresAcross
    context.setTransform(1, 0, 0, 1, 0, 0)
    context.fillStyle = MAP_WATER
    context.fillRect(0, 0, pixels, pixels)
    context.translate(pixels / 2, pixels / 2)
    context.rotate(-yaw - Math.PI / 2)
    context.scale(scale, scale)
    context.translate(-player.x, -player.z)
    context.drawImage(this.city, -HALF_SIZE, -HALF_SIZE, HALF_SIZE * 2, HALF_SIZE * 2)
    paintRoute(context, route, 5 / (scale / this.pixelRatio))

    context.setTransform(1, 0, 0, 1, pixels / 2, pixels / 2)
    if (!board.current) this.paintOffers(board, player, yaw, scale)
    if (destination) this.paintDestination(destination.x - player.x, destination.z - player.z, yaw, scale)
    paintPlayer(context, 0, 0, player.heading - yaw - Math.PI / 2, 9 * this.pixelRatio)
  }

  private paintOffers({ offers }: JobBoard, player: Player, yaw: number, scale: number) {
    const turn = -yaw - Math.PI / 2
    for (const { plan, x, z } of offers) {
      const [dx, dz] = [(x - player.x) * scale, (z - player.z) * scale]
      const [across, down] = [dx * Math.cos(turn) - dz * Math.sin(turn), dx * Math.sin(turn) + dz * Math.cos(turn)]
      if (Math.hypot(across, down) < this.context.canvas.width / 2) paintJobSign(this.context, plan.kind, across, down, SIGN_RADIUS * this.pixelRatio)
    }
  }

  /** Stays on the rim when the destination is off the map. */
  private paintDestination(dx: number, dz: number, yaw: number, scale: number) {
    const angle = Math.atan2(dz, dx) - yaw - Math.PI / 2
    const radius = 6 * this.pixelRatio
    const distance = Math.min(Math.hypot(dx, dz) * scale, this.context.canvas.width / 2 - radius * 1.6)
    this.context.beginPath()
    this.context.arc(Math.cos(angle) * distance, Math.sin(angle) * distance, radius, 0, Math.PI * 2)
    this.context.fillStyle = MAP_ROUTE
    this.context.strokeStyle = '#fff'
    this.context.lineWidth = 2 * this.pixelRatio
    this.context.fill()
    this.context.stroke()
  }
}

function paintCity(painter: MapPainter, pixels: number): HTMLCanvasElement {
  const canvas = element('canvas', { width: pixels, height: pixels })
  const context = canvas.getContext('2d')!
  const scale = pixels / (HALF_SIZE * 2)
  context.scale(scale, scale)
  context.translate(HALF_SIZE, HALF_SIZE)
  painter.paint(context, scale, { x: -HALF_SIZE, z: -HALF_SIZE, width: HALF_SIZE * 2, height: HALF_SIZE * 2 })
  return canvas
}
