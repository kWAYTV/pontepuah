import { element } from '../interface/element.ts'
import { type TextKey, text } from '../language/text.ts'
import type { Player } from '../player/player.ts'
import { preference } from '../progress/preferences.ts'

interface Step {
  keys: string[]
  action: TextKey
  isDone(situation: Situation): boolean
}

interface Situation {
  walked: number
  isLooking: boolean
  hasOpenedMap: boolean
}

const STEPS: Step[] = [
  { keys: ['W', 'A', 'S', 'D'], action: 'move', isDone: ({ walked }) => walked > 6 },
  { keys: [], action: 'dragToLook', isDone: ({ isLooking }) => isLooking },
  { keys: ['M'], action: 'seeJobsOnMap', isDone: ({ hasOpenedMap }) => hasOpenedMap },
]
const learned = preference('first-steps', 0)

/** Teaches the keys one at a time, the first time someone plays with a keyboard. */
export class FirstSteps {
  readonly content = element('p', { className: 'first-steps', hidden: true })
  hasOpenedMap = false
  private step = matchMedia('(pointer: fine)').matches ? learned.get() : STEPS.length
  private shown: Step | undefined
  private walked = 0

  update(seconds: number, player: Player, isLooking: boolean, hasRoom: boolean) {
    const step = STEPS[this.step]
    this.content.hidden = !step || !hasRoom
    if (!step) return
    if (step !== this.shown) {
      this.shown = step
      this.content.replaceChildren(...step.keys.map((key) => element('kbd', {}, key)), text(step.action))
    }
    this.walked += player.speed * seconds
    if (step.isDone({ walked: this.walked, isLooking, hasOpenedMap: this.hasOpenedMap })) learned.set(++this.step)
  }
}
