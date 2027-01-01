import { element, setText } from '../interface/element.ts'

/** The street's name, on a plate like the ones on the city's walls. */
export class StreetPlate {
  readonly content = element('p', { className: 'street-plate', hidden: true })

  show(name: string) {
    this.content.hidden = name === ''
    setText(this.content, name)
  }
}
