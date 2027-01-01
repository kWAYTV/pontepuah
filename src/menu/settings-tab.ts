import { type QualityLevel, QUALITY } from '../game/quality.ts'
import { element } from '../interface/element.ts'
import { formatHour } from '../language/clock.ts'
import { changeLanguage, currentLanguage, type Language, LANGUAGES, text } from '../language/text.ts'
import { keyboardHelp } from './keyboard-help.ts'
import type { MenuTab } from './menu.ts'
import './settings.css'

export interface Settings {
  quality: { get(): QualityLevel; set(level: QualityLevel): void }
  sound: { get(): boolean; set(isOn: boolean): void }
  rain: { get(): boolean; set(isOn: boolean): void }
  hour: { get(): number; set(hour: number): void }
}

export class SettingsTab implements MenuTab {
  readonly content = element('div', { className: 'settings' })
  private readonly settings: Settings

  constructor(settings: Settings) {
    this.settings = settings
  }

  open() {
    const { quality, sound, rain, hour } = this.settings
    const levels = Object.keys(QUALITY) as QualityLevel[]
    this.content.replaceChildren(
      slider(text('hour'), hour.get(), hour.set),
      toggle(text('rain'), rain.get(), rain.set),
      toggle(text('sound'), sound.get(), sound.set),
      choice(text('quality'), levels.map((level) => [level, text(level)]), quality.get(), quality.set),
      choice(text('language'), Object.entries(LANGUAGES) as [Language, string][], currentLanguage(), changeLanguage),
      ...(matchMedia('(pointer: fine)').matches ? [keyboardHelp()] : []),
    )
  }
}

function slider(label: string, value: number, onChange: (value: number) => void): HTMLElement {
  const input = element('input', { type: 'range', min: '0', max: '23.9', step: '0.1', value: String(value) })
  const shown = element('output', {}, formatHour(value))
  input.addEventListener('input', () => {
    shown.value = formatHour(Number(input.value))
    onChange(Number(input.value))
  })
  return element('label', { className: 'setting' }, label, input, shown)
}

function toggle(label: string, isOn: boolean, onChange: (isOn: boolean) => void): HTMLElement {
  const input = element('input', { type: 'checkbox', checked: isOn, attributes: { role: 'switch' } })
  input.addEventListener('change', () => onChange(input.checked))
  return element('label', { className: 'setting' }, label, input)
}

function choice<T extends string>(label: string, options: [T, string][], current: T, onChange: (value: T) => void): HTMLElement {
  const name = label.replace(/\s/g, '-')
  return element(
    'fieldset',
    { className: 'setting' },
    element('legend', {}, label),
    element(
      'div',
      { className: 'choice' },
      ...options.map(([value, title]) => {
        const input = element('input', { type: 'radio', name, checked: value === current })
        input.addEventListener('change', () => onChange(value))
        return element('label', {}, input, title)
      }),
    ),
  )
}
