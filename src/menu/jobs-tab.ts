import { element } from '../interface/element.ts'
import { icon, type IconName } from '../interface/icons.ts'
import type { JobBoard } from '../jobs/job-board.ts'
import type { JobOffer } from '../jobs/job-offer.ts'
import { describeOffer, JOB_ICONS } from '../jobs/job-words.ts'
import { formatClock } from '../language/clock.ts'
import { formatDistance } from '../language/distance.ts'
import { text } from '../language/text.ts'
import type { Player } from '../player/player.ts'
import type { Progress } from '../progress/progress.ts'
import type { MenuTab } from './menu.ts'

/** Who has work nearby. Choosing one marks the way to them. */
export class JobsTab implements MenuTab {
  readonly content = element('div', { className: 'menu-rows' })
  private readonly board: JobBoard
  private readonly player: Player
  private readonly progress: Progress
  private readonly parrotCount: number
  private readonly onChoose: (offer: JobOffer) => void

  constructor(board: JobBoard, player: Player, progress: Progress, parrotCount: number, onChoose: (offer: JobOffer) => void) {
    this.board = board
    this.player = player
    this.progress = progress
    this.parrotCount = parrotCount
    this.onChoose = onChoose
  }

  open() {
    const { current, offers } = this.board
    if (current) {
      const quit = () => {
        this.board.quit(this.player)
        this.open()
      }
      this.content.replaceChildren(
        element('p', { className: 'menu-current' }, current.stop.task),
        element('button', { className: 'button', onclick: quit }, text('quitJob')),
      )
      return
    }
    const nearest = offers.map((offer) => ({ offer, distance: this.distanceTo(offer) })).sort((a, b) => a.distance - b.distance)
    this.content.replaceChildren(...nearest.map(({ offer, distance }) => this.offerRow(offer, distance)), this.parrotsRow())
  }

  private offerRow(offer: JobOffer, distance: number): HTMLElement {
    const { kind, pay } = offer.plan
    const { bestLap } = this.progress
    const detail = kind === 'race' && bestLap !== undefined ? text('bestLap', { time: formatClock(bestLap) }) : text('from', { place: offer.from })
    return element(
      'button',
      { className: 'menu-row', onclick: () => this.onChoose(offer) },
      ...rowStart(JOB_ICONS[kind], describeOffer(offer), detail),
      element('span', { className: 'menu-row-end' }, element('b', {}, text('euros', { euros: pay })), element('span', {}, formatDistance(distance))),
    )
  }

  private parrotsRow(): HTMLElement {
    const found = this.progress.parrots.length
    return element(
      'div',
      { className: 'menu-row' },
      ...rowStart('bird', text('parrots'), text('parrotsAbout')),
      element('span', { className: 'menu-row-end' }, element('b', {}, text('parrotsFound', { found, total: this.parrotCount }))),
    )
  }

  private distanceTo({ x, z }: JobOffer): number {
    return Math.hypot(x - this.player.x, z - this.player.z)
  }
}

function rowStart(name: IconName, title: string, detail: string): Node[] {
  return [icon(name), element('span', { className: 'menu-row-name' }, element('b', {}, title), element('span', {}, detail))]
}
