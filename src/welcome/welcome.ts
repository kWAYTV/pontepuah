import { element, setText } from '../interface/element.ts'
import { text } from '../language/text.ts'
import { creditsDialog } from './credits.ts'
import { CrossingParrot } from './crossing-parrot.ts'
import bridge from './ponte-do-burgo.svg'
import './welcome.css'

/** The first screen. It covers the city until the player goes in, so nobody sees it half built. */
export class Welcome {
  readonly content: HTMLElement
  private readonly button = element('button', { className: 'button welcome-start' })
  private readonly message = element('p', {}, text('loading'))
  private readonly parrot = new CrossingParrot()

  constructor() {
    const credits = creditsDialog()
    this.button.hidden = true
    this.content = element(
      'main',
      { className: 'welcome' },
      element(
        'div',
        { className: 'welcome-words' },
        element('h1', {}, 'Pontepuah'),
        element('p', { className: 'welcome-tagline' }, text('tagline')),
        element('div', { className: 'welcome-action' }, this.message, this.button),
        element('button', { className: 'welcome-credits', onclick: () => credits.showModal() }, text('credits')),
      ),
      element('div', { className: 'welcome-scene' }, element('img', { src: bridge, alt: '' }), this.parrot.content),
      credits,
    )
  }

  showProgress(fraction: number) {
    this.parrot.walkTo(fraction)
  }

  /** Resolves when the player wants to go in. */
  ready(): Promise<void> {
    this.parrot.arrive()
    this.message.hidden = true
    this.offer(text('start'))
    return new Promise((resolve) => {
      this.button.onclick = () => {
        this.leave()
        resolve()
      }
    })
  }

  fail() {
    this.parrot.stop()
    setText(this.message, text('loadFailed'))
    this.offer(text('retry'))
    this.button.onclick = () => location.reload()
  }

  private leave() {
    this.content.inert = true
    const fading = this.content.animate({ opacity: [1, 0] }, { duration: 450, easing: 'ease-in', fill: 'forwards' })
    fading.onfinish = () => this.content.remove()
  }

  private offer(label: string) {
    this.button.hidden = false
    setText(this.button, label)
    this.button.focus({ focusVisible: false } as FocusOptions)
  }
}
