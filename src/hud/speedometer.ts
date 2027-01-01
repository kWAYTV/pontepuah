import { element, setText } from '../interface/element.ts'
import { text } from '../language/text.ts'
import type { Player } from '../player/player.ts'

const TOLERANCE = 3

/** Speed, beside the limit sign of the street. */
export class Speedometer {
  private readonly speed = element('b')
  private readonly limit = element('span', { className: 'limit-sign', title: text('speedLimit') })
  readonly content = element(
    'div',
    { className: 'speedometer', hidden: true },
    this.limit,
    element('p', {}, this.speed, ' km/h'),
  )
  private limitValue: number | undefined

  setLimit(limit: number | undefined) {
    this.limitValue = limit
    this.limit.hidden = limit === undefined
    if (limit !== undefined) setText(this.limit, String(limit))
  }

  update({ vehicle, speed }: Player) {
    this.content.hidden = !vehicle
    if (!vehicle) return
    const kilometresPerHour = Math.round(speed * 3.6)
    setText(this.speed, String(kilometresPerHour))
    this.content.classList.toggle('too-fast', this.limitValue !== undefined && kilometresPerHour > this.limitValue + TOLERANCE)
  }
}
