import { VEHICLES, VEHICLES_FOR_SALE, type VehicleForSale } from '../driving/vehicle-catalog.ts'
import { element } from '../interface/element.ts'
import { text } from '../language/text.ts'
import type { Progress } from '../progress/progress.ts'
import type { MenuTab } from './menu.ts'

type Pictures = Record<VehicleForSale, string>

/** The garage: a picture of each vehicle that brings it, or buys it first. */
export class VehiclesTab implements MenuTab {
  readonly content = element('div', { className: 'garage' })
  private pictures: Promise<Pictures> | undefined
  private readonly progress: Progress
  private readonly takePictures: () => Promise<Pictures>
  private readonly onBring: (kind: VehicleForSale) => void

  constructor(progress: Progress, takePictures: () => Promise<Pictures>, onBring: (kind: VehicleForSale) => void) {
    this.progress = progress
    this.takePictures = takePictures
    this.onBring = onBring
  }

  open() {
    const sorted = VEHICLES_FOR_SALE.toSorted((a, b) => this.costOf(a) - this.costOf(b))
    const tiles = sorted.map((kind) => this.tileFor(kind))
    this.content.replaceChildren(...tiles.map(({ tile }) => tile))
    this.pictures ??= this.takePictures()
    void this.pictures.then((pictures) => tiles.forEach(({ kind, picture }) => (picture.src = pictures[kind])))
  }

  private tileFor(kind: VehicleForSale) {
    const cost = this.costOf(kind)
    const missing = cost - this.progress.euros
    const picture = element('img', { alt: '', width: 320, height: 200 })
    const choose = () => {
      if (this.progress.owns(kind) || this.progress.buy(kind, cost)) this.onBring(kind)
    }
    const action = cost === 0 ? text('bringVehicle') : missing > 0 ? text('noMoney', { euros: missing }) : text('buyVehicle', { euros: cost })
    const tile = element('button', { disabled: missing > 0, onclick: choose }, picture, element('b', {}, text(kind)), element('span', {}, action))
    return { kind, tile, picture }
  }

  private costOf(kind: VehicleForSale): number {
    return this.progress.owns(kind) ? 0 : (VEHICLES[kind].price ?? 0)
  }
}
