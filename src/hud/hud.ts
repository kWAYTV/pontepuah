import type { Controls } from '../controls/controls.ts'
import { element } from '../interface/element.ts'
import { icon } from '../interface/icons.ts'
import type { JobBoard } from '../jobs/job-board.ts'
import { text } from '../language/text.ts'
import type { Minimap } from '../map/minimap.ts'
import type { Player } from '../player/player.ts'
import type { StreetNetwork, StreetPosition } from '../streets/street-network.ts'
import { FirstSteps } from './first-steps.ts'
import { JobCard } from './job-card.ts'
import { Prompts } from './prompts.ts'
import { Speedometer } from './speedometer.ts'
import { StreetPlate } from './street-plate.ts'
import { Wallet } from './wallet.ts'
import './hud.css'

const STREET_REACH = 25
const SECONDS_BETWEEN_LOOKUPS = 0.25

/** What stays on screen while playing. */
export class Hud {
  readonly content: HTMLElement
  readonly firstSteps = new FirstSteps()
  private readonly plate = new StreetPlate()
  private readonly speedometer = new Speedometer()
  private readonly job = new JobCard()
  private readonly wallet = new Wallet()
  private readonly prompts: Prompts
  private sinceLookup = Infinity
  private readonly streets: StreetNetwork

  constructor(streets: StreetNetwork, minimap: Minimap, controls: Controls) {
    this.streets = streets
    this.prompts = new Prompts(controls)
    this.prompts.content.prepend(this.firstSteps.content)
    const openMenu = element('button', { className: 'round-button', onclick: () => controls.press('menu'), ariaLabel: text('menu'), title: text('menu') }, icon('menu'))
    this.content = element(
      'div',
      { className: 'hud', hidden: true },
      this.job.content,
      element('div', { className: 'hud-corner' }, this.wallet.content, openMenu),
      minimap.button,
      this.plate.content,
      this.prompts.content,
      this.speedometer.content,
    )
    // A button that keeps the focus would be pressed again by the space bar.
    this.content.addEventListener('mousedown', (event) => event.preventDefault())
  }

  update(seconds: number, player: Player, board: JobBoard, euros: number, isLooking: boolean) {
    this.job.update(board.current, player)
    this.wallet.update(seconds, euros)
    this.firstSteps.update(seconds, player, isLooking, this.prompts.isEmpty)
    this.sinceLookup += seconds
    if (this.sinceLookup > SECONDS_BETWEEN_LOOKUPS) {
      this.sinceLookup = 0
      const nearest = this.streets.nearest(player.x, player.z, STREET_REACH)
      this.plate.show(this.nameNear(player, nearest))
      this.speedometer.setLimit(nearest?.street.speedLimit)
      this.prompts.update(player, board.offerFor(player))
    }
    this.speedometer.update(player)
  }

  /** Unnamed paths take the name of the street beside them. */
  private nameNear({ x, z }: Player, nearest: StreetPosition | undefined): string {
    return nearest?.street.name || (this.streets.nearest(x, z, STREET_REACH, ({ name }) => name !== '')?.street.name ?? '')
  }
}
