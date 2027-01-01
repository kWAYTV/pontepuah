import { element } from '../interface/element.ts'
import { text } from '../language/text.ts'
import ravachol from './ravachol.svg'

/** Ravachol, who crosses the bridge while the city loads. */
export class CrossingParrot {
  readonly content = element('div', { className: 'crossing-parrot', role: 'progressbar', ariaLabel: text('loading') }, element('img', { src: ravachol, alt: '' }))
  private crossed = 0

  constructor() {
    this.walkTo(0)
  }

  /** `fraction` is how much of the bridge is behind him. He never walks back. */
  walkTo(fraction: number) {
    this.crossed = Math.max(this.crossed, fraction)
    this.content.style.setProperty('--crossed', String(this.crossed))
    this.content.ariaValueNow = String(Math.round(this.crossed * 100))
  }

  arrive() {
    this.walkTo(1)
    this.stop()
  }

  stop() {
    this.content.classList.add('standing')
  }
}
