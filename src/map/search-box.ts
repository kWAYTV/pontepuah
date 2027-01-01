import { element } from '../interface/element.ts'
import { text } from '../language/text.ts'
import type { Search, SearchResult } from './search.ts'

export class SearchBox {
  readonly content: HTMLElement
  private readonly input = element('input', {
    type: 'search',
    placeholder: text('searchPlaces'),
    ariaLabel: text('searchPlaces'),
    autocomplete: 'off',
    spellcheck: false,
  })
  private readonly results = element('div', { className: 'search-results', hidden: true })
  private readonly search: Search
  private readonly onChoose: (result: SearchResult) => void

  constructor(search: Search, onChoose: (result: SearchResult) => void) {
    this.search = search
    this.onChoose = onChoose
    this.content = element('form', { className: 'search' }, this.input, this.results)
    this.input.addEventListener('input', () => this.showResults())
    this.content.addEventListener('submit', (event) => {
      event.preventDefault()
      const [first] = this.search.find(this.input.value)
      if (first) this.choose(first)
    })
  }

  private showResults() {
    const found = this.search.find(this.input.value)
    this.results.hidden = this.input.value.trim() === ''
    this.results.replaceChildren(
      ...found.map((result) => element('button', { type: 'button', onclick: () => this.choose(result) }, result.name)),
    )
    if (found.length === 0) this.results.append(element('p', {}, text('noResults')))
  }

  private choose(result: SearchResult) {
    this.input.value = result.name
    this.input.blur()
    this.results.hidden = true
    this.onChoose(result)
  }
}
