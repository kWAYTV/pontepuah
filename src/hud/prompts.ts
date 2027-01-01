import type { Controls } from '../controls/controls.ts'
import { element, setText } from '../interface/element.ts'
import { icon } from '../interface/icons.ts'
import { canDo } from '../jobs/errand.ts'
import type { JobOffer } from '../jobs/job-offer.ts'
import { describeOffer, JOB_ICONS } from '../jobs/job-words.ts'
import { formatClock } from '../language/clock.ts'
import { text } from '../language/text.ts'
import type { Player } from '../player/player.ts'
import './prompts.css'

/** What the player can do right here. Each one is a key and also a button. */
export class Prompts {
  private readonly jobIcon = element('span', { className: 'prompt-icon' })
  private readonly jobName = element('b')
  private readonly jobDetail = element('span')
  private readonly job: HTMLButtonElement
  private readonly vehicle: HTMLButtonElement
  readonly content: HTMLElement
  private offer: JobOffer | undefined

  constructor(controls: Controls) {
    this.job = element(
      'button',
      { className: 'prompt', hidden: true, onclick: () => controls.press('accept') },
      element('kbd', {}, 'F'),
      this.jobIcon,
      element('span', { className: 'prompt-job' }, this.jobName, this.jobDetail),
    )
    this.vehicle = element('button', { className: 'prompt prompt-vehicle', hidden: true, onclick: () => controls.press('enter') }, element('kbd', {}, 'E'), text('enterVehicle'))
    this.content = element('div', { className: 'prompts' }, this.job, this.vehicle)
  }

  get isEmpty(): boolean {
    return Boolean(this.job.hidden && this.vehicle.hidden)
  }

  update(player: Player, offer: JobOffer | undefined) {
    this.vehicle.hidden = !player.canEnterVehicle
    this.job.hidden = !offer
    if (!offer) return
    if (offer !== this.offer) {
      this.offer = offer
      this.jobIcon.replaceChildren(icon(JOB_ICONS[offer.plan.kind]))
      setText(this.jobName, describeOffer(offer))
    }
    const { plan } = offer
    const time = plan.timeLimit === undefined ? '' : text('inTime', { time: formatClock(plan.timeLimit) })
    setText(this.jobDetail, canDo(plan, player) ? [text('euros', { euros: plan.pay }), time].filter(Boolean).join(' ') : text('taxiNeedsCar'))
    this.job.disabled = !canDo(plan, player)
  }
}
