import { element, setText } from '../interface/element.ts'
import { text } from '../language/text.ts'

const SECONDS_TO_COUNT = 0.8

/** The player's money, which counts up when they are paid. */
export class Wallet {
  readonly content = element('p', { className: 'euros' })
  private shown: number | undefined
  private perSecond = 0
  private target = 0

  update(seconds: number, euros: number) {
    this.shown ??= euros
    if (euros !== this.target) {
      this.target = euros
      this.perSecond = Math.abs(euros - this.shown) / SECONDS_TO_COUNT
    }
    const left = euros - this.shown
    this.shown += Math.sign(left) * Math.min(Math.abs(left), this.perSecond * seconds)
    setText(this.content, text('euros', { euros: Math.round(this.shown) }))
  }
}
