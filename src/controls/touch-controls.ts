import { element } from '../interface/element.ts'
import { icon } from '../interface/icons.ts'
import { text } from '../language/text.ts'
import type { Controls } from './controls.ts'
import { TouchStick } from './touch-stick.ts'
import './touch-controls.css'

/** Thumb controls for phones: a stick on the left and buttons on the right. */
export class TouchControls {
  readonly content: HTMLElement
  private readonly enter: HTMLButtonElement
  private readonly jump: HTMLButtonElement
  private readonly brake: HTMLButtonElement
  private readonly horn: HTMLButtonElement

  constructor(controls: Controls) {
    this.enter = touchButton('door', text('enterVehicle'), () => controls.press('enter'))
    this.jump = touchButton('up', text('jump'), () => controls.press('jump'))
    this.horn = touchButton('horn', text('horn'), () => controls.press('horn'))
    this.brake = touchButton('brake', text('brake'), () => {
      controls.isBraking = true
    })
    const release = () => {
      controls.isBraking = false
    }
    this.brake.addEventListener('pointerup', release)
    this.brake.addEventListener('pointercancel', release)
    this.content = element(
      'div',
      { className: 'touch-controls', hidden: true },
      new TouchStick(controls).content,
      element('div', { className: 'touch-buttons' }, this.enter, this.horn, this.brake, this.jump),
    )
  }

  update(isDriving: boolean, canEnter: boolean) {
    this.enter.hidden = !isDriving && !canEnter
    this.enter.ariaLabel = text(isDriving ? 'leaveVehicle' : 'enterVehicle')
    this.jump.hidden = isDriving
    this.brake.hidden = this.horn.hidden = !isDriving
  }
}

function touchButton(name: Parameters<typeof icon>[0], label: string, onPress: () => void): HTMLButtonElement {
  const button = element('button', { className: 'touch-button', ariaLabel: label }, icon(name))
  button.addEventListener('pointerdown', (event) => {
    event.preventDefault()
    button.setPointerCapture(event.pointerId)
    onPress()
  })
  return button
}
