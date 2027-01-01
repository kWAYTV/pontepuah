import { element } from '../interface/element.ts'

const SECONDS_SHOWN = 4

/** Short messages that go away on their own. */
export class Notices {
  readonly content = element('div', { className: 'notices', attributes: { role: 'status' } })

  show(message: string) {
    const notice = element('p', {}, message)
    this.content.replaceChildren(notice)
    setTimeout(() => notice.remove(), SECONDS_SHOWN * 1000)
  }
}
