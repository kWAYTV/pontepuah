import { element } from '../interface/element.ts'
import { type TextKey, text } from '../language/text.ts'

const KEYS: [keys: string[], action: TextKey][] = [
  [['W', 'A', 'S', 'D'], 'move'],
  [['Shift'], 'run'],
  [[text('spaceBar')], 'jumpOrBrake'],
  [['E'], 'enterOrLeave'],
  [['F'], 'acceptJob'],
  [['M'], 'map'],
  [['V'], 'camera'],
  [['H'], 'horn'],
  [['R'], 'recover'],
]

export function keyboardHelp(): HTMLElement {
  return element(
    'section',
    { className: 'keyboard-help' },
    element('h2', {}, text('controls')),
    element('dl', {}, ...KEYS.flatMap(([keys, action]) => [element('dt', {}, ...keys.map((key) => element('kbd', {}, key))), element('dd', {}, text(action))])),
  )
}
