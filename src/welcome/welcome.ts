import { element, setText } from '../interface/element.ts'
import { text } from '../language/text.ts'
import { creditsDialog } from './credits.ts'
import './welcome.css'

/** The first screen: the name, how the loading is going, and the way in. */
export class Welcome {
  readonly content: HTMLElement
  private readonly button = element('button', { className: 'button primary' })
  private readonly message = element('p', { className: 'welcome-message' })
  private readonly bar = element('progress', { max: 1, value: 0, ariaLabel: text('loading') })

  constructor() {
    const credits = creditsDialog()
    this.button.hidden = true
    this.message.hidden = true
    this.content = element(
      'main',
      { className: 'welcome' },
      element('h1', {}, 'Pontepuah'),
      element('p', {}, text('tagline')),
      element('div', { className: 'welcome-action' }, this.bar, this.message, this.button),
      element('button', { className: 'welcome-credits', onclick: () => credits.showModal() }, text('credits')),
      credits,
    )
  }

  showProgress(fraction: number) {
    this.bar.value = Math.max(this.bar.value, fraction)
  }

  /** Resolves when the player wants to go in. */
  ready(): Promise<void> {
    this.bar.hidden = true
    this.offer(text('start'))
    return new Promise((resolve) => {
      this.button.onclick = () => {
        this.content.remove()
        resolve()
      }
    })
  }

  fail() {
    this.bar.hidden = true
    this.message.hidden = false
    setText(this.message, text('loadFailed'))
    this.offer(text('retry'))
    this.button.onclick = () => location.reload()
  }

  private offer(label: string) {
    this.button.hidden = false
    setText(this.button, label)
    this.button.focus({ focusVisible: false } as FocusOptions)
  }
}
