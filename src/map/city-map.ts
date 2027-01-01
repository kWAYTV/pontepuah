import { element, setText } from '../interface/element.ts'
import type { JobBoard } from '../jobs/job-board.ts'
import type { JobOffer } from '../jobs/job-offer.ts'
import { paintJobSign } from '../jobs/job-sign.ts'
import { describeOffer } from '../jobs/job-words.ts'
import { text } from '../language/text.ts'
import type { Destination, Guide } from '../navigation/guide.ts'
import type { Place } from '../places/place.ts'
import type { Player } from '../player/player.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import { MAP_ROUTE, MAP_WATER } from './map-colors.ts'
import { paintLabels } from './map-labels.ts'
import { type MapPainter, paintPlayer, paintRoute } from './map-painter.ts'
import { MapView } from './map-view.ts'
import { SearchBox } from './search-box.ts'
import { Search } from './search.ts'
import './city-map.css'

const TAP_REACH = 26
const FOUND_SCALE = 2.4
const SIGN_RADIUS = 15

interface CityMapActions {
  travelTo(x: number, z: number): void
  share(x: number, z: number): void
}

/** The full map: look around, search, and choose where to go. */
export class CityMap {
  readonly content: HTMLElement
  private readonly canvas = element('canvas', { className: 'city-map-canvas' })
  private readonly view = new MapView(this.canvas, () => this.requestPaint(), (x, z) => this.choose(this.placeAt(x, z)))
  private readonly chosenName = element('h2')
  private readonly card: HTMLElement
  private readonly routeButton = element('button', { className: 'button primary', onclick: () => this.toggleRoute() })
  private chosen: Destination | undefined
  private isPaintRequested = false
  private readonly painter: MapPainter
  private readonly streets: StreetNetwork
  private readonly places: Place[]
  private readonly player: Player
  private readonly guide: Guide
  private readonly board: JobBoard

  constructor(
    painter: MapPainter,
    streets: StreetNetwork,
    places: Place[],
    player: Player,
    guide: Guide,
    board: JobBoard,
    { travelTo, share }: CityMapActions,
  ) {
    this.painter = painter
    this.streets = streets
    this.places = places
    this.player = player
    this.guide = guide
    this.board = board
    const search = new SearchBox(new Search(streets.streets, places), (result) => {
      this.view.centerOn(result.x, result.z, FOUND_SCALE)
      this.choose(result)
    })
    const withChosen = (action: (x: number, z: number) => void) => () => {
      if (this.chosen) action(this.chosen.x, this.chosen.z)
    }
    this.card = element(
      'div',
      { className: 'city-map-card', hidden: true },
      this.chosenName,
      element(
        'div',
        { className: 'city-map-actions' },
        this.routeButton,
        element('button', { className: 'button', onclick: withChosen(travelTo) }, text('travel')),
        element('button', { className: 'button', onclick: withChosen(share) }, text('share')),
      ),
    )
    this.content = element('div', { className: 'city-map' }, this.canvas, search.content, this.card)
    new ResizeObserver(() => this.requestPaint()).observe(this.canvas)
  }

  open() {
    this.choose(this.guide.destination)
    this.view.centerOn(this.player.x, this.player.z)
  }

  private choose(destination: Destination | undefined) {
    this.chosen = destination
    this.card.hidden = !destination
    if (destination) setText(this.chosenName, destination.name)
    this.labelRouteButton()
    this.requestPaint()
  }

  private toggleRoute() {
    this.guide.choose(this.isRouted ? undefined : this.chosen)
    this.guide.update(0, this.player)
    this.labelRouteButton()
    this.requestPaint()
  }

  private get isRouted(): boolean {
    return this.chosen !== undefined && this.guide.destination?.name === this.chosen.name
  }

  private labelRouteButton() {
    setText(this.routeButton, text(this.isRouted ? 'clearRoute' : 'setRoute'))
  }

  /** The job or the place under the finger, or else the street. */
  private placeAt(x: number, z: number): Destination | undefined {
    const reach = TAP_REACH / this.view.scale
    const offer = closest(this.visibleOffers, x, z, reach)
    if (offer) return { name: describeOffer(offer), x: offer.x, z: offer.z }
    const place = closest(this.places, x, z, reach)
    if (place) return place
    const street = this.streets.nearest(x, z, reach * 3, ({ name }) => name !== '')
    return street && { name: street.street.name, x: street.x, z: street.z }
  }

  /** Nobody offers work to someone who is already working. */
  private get visibleOffers(): JobOffer[] {
    return this.board.current ? [] : this.board.offers
  }

  private requestPaint() {
    if (this.isPaintRequested) return
    this.isPaintRequested = true
    requestAnimationFrame(() => {
      this.isPaintRequested = false
      this.paint()
    })
  }

  private paint() {
    const { canvas, view } = this
    const { clientWidth: width, clientHeight: height } = canvas
    if (width === 0) return
    const ratio = Math.min(devicePixelRatio, 2)
    canvas.width = width * ratio
    canvas.height = height * ratio
    const context = canvas.getContext('2d')!
    context.fillStyle = MAP_WATER
    context.fillRect(0, 0, canvas.width, canvas.height)

    const scale = view.scale * ratio
    const corner = view.toWorld(0, 0)
    context.setTransform(scale, 0, 0, scale, -corner.x * scale, -corner.z * scale)
    this.painter.paint(context, scale, { ...corner, width: width / view.scale, height: height / view.scale })
    paintRoute(context, this.guide.route, 5 / view.scale)

    context.setTransform(ratio, 0, 0, ratio, 0, 0)
    paintLabels(context, view, this.streets.streets, this.places)
    for (const { plan, x, z } of this.visibleOffers) {
      const point = view.toPixels(x, z)
      paintJobSign(context, plan.kind, point.x, point.y, SIGN_RADIUS)
    }
    if (this.chosen) paintPin(context, view.toPixels(this.chosen.x, this.chosen.z))
    const me = view.toPixels(this.player.x, this.player.z)
    paintPlayer(context, me.x, me.y, this.player.heading, 11)
  }
}

function closest<T extends { x: number; z: number }>(candidates: T[], x: number, z: number, reach: number): T | undefined {
  const distanceTo = (candidate: T) => Math.hypot(candidate.x - x, candidate.z - z)
  return candidates.reduce<T | undefined>((best, candidate) => (distanceTo(candidate) < (best ? distanceTo(best) : reach) ? candidate : best), undefined)
}

function paintPin(context: CanvasRenderingContext2D, { x, y }: { x: number; y: number }) {
  context.beginPath()
  context.arc(x, y - 18, 9, Math.PI * 0.85, Math.PI * 0.15)
  context.lineTo(x, y)
  context.closePath()
  context.fillStyle = MAP_ROUTE
  context.strokeStyle = '#fff'
  context.lineWidth = 3
  context.stroke()
  context.fill()
}
