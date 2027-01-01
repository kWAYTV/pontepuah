import { formatClock } from '../language/clock.ts'
import type { Notices } from '../hud/notices.ts'
import type { JobBoard, JobResult } from '../jobs/job-board.ts'
import { text } from '../language/text.ts'
import type { Guide } from '../navigation/guide.ts'
import type { ParrotHunt } from '../parrots/parrot-hunt.ts'
import type { Player } from '../player/player.ts'
import type { Progress } from '../progress/progress.ts'

const PARROT_REWARD = 25
const ALL_PARROTS_REWARD = 500
const CHOSEN_DESTINATION_RADIUS = 4

/** Things to do in the city, and what they pay. */
export class Activities {
  readonly board: JobBoard
  /** Set once the sound is on, after the player's first click. */
  onReward: () => void = () => {}
  private readonly parrots: ParrotHunt
  private readonly player: Player
  private readonly guide: Guide
  private readonly progress: Progress
  private readonly notices: Notices

  constructor(board: JobBoard, parrots: ParrotHunt, player: Player, guide: Guide, progress: Progress, notices: Notices) {
    this.board = board
    this.parrots = parrots
    this.player = player
    this.guide = guide
    this.progress = progress
    this.notices = notices
  }

  get stopRadius(): number {
    return this.board.current?.stop.radius ?? CHOSEN_DESTINATION_RADIUS
  }

  /** Says yes to whoever is beside the player, if they have work. */
  takeJob() {
    const offer = this.board.offerFor(this.player)
    if (offer && this.board.take(offer, this.player)) this.guide.choose(undefined)
  }

  update(seconds: number) {
    const result = this.board.update(seconds, this.player)
    if (result) this.finishJob(result)
    this.guide.assign(this.board.current?.stop)
    const parrot = this.parrots.update(seconds, this.player, this.progress.parrots)
    if (parrot) this.findParrot(parrot.name)
  }

  private finishJob({ plan, outcome }: JobResult) {
    if (outcome === 'failed') {
      this.notices.show(text('jobFailed'))
      return
    }
    const { pay, tip } = outcome
    this.progress.earn(pay + tip)
    const isRecord = plan.kind === 'race' && this.progress.finishLap(outcome.seconds)
    this.notices.show(
      isRecord ? text('newRecord', { time: formatClock(outcome.seconds) }) : text(tip > 0 ? 'jobDoneWithTip' : 'jobDone', { pay, tip }),
    )
    this.onReward()
  }

  private findParrot(place: string) {
    this.progress.findParrot(place)
    const hasAll = this.progress.parrots.length === this.parrots.parrots.length
    this.progress.earn(hasAll ? ALL_PARROTS_REWARD : PARROT_REWARD)
    this.notices.show(hasAll ? text('allParrotsFound') : text('parrotFound', { place }))
    this.onReward()
  }
}
