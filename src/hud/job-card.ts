import { element, setText } from '../interface/element.ts'
import type { Errand } from '../jobs/errand.ts'
import { formatClock } from '../language/clock.ts'
import { formatDistance } from '../language/distance.ts'
import { text } from '../language/text.ts'
import type { Player } from '../player/player.ts'

const HURRY_SECONDS = 15

/** What to do next, how far it is and how much time is left. */
export class JobCard {
  private readonly clock = element('b')
  private readonly task = element('p')
  private readonly distance = element('span')
  readonly content = element('div', { className: 'job-card', hidden: true }, this.clock, this.task, this.distance)

  update(errand: Errand | undefined, player: Player) {
    this.content.hidden = !errand
    if (!errand) return
    const { clock, plan, stop } = errand
    setText(this.task, errand.canDo(player) ? stop.task : text('taxiNeedsCar'))
    setText(this.clock, formatClock(clock))
    setText(this.distance, formatDistance(Math.hypot(stop.x - player.x, stop.z - player.z)))
    this.clock.classList.toggle('hurry', plan.timeLimit !== undefined && clock < HURRY_SECONDS)
  }
}
