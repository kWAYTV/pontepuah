import { element } from '../interface/element.ts'
import { icon, type IconName } from '../interface/icons.ts'
import { text } from '../language/text.ts'
import './menu.css'

export interface MenuTab {
  content: HTMLElement
  /** Called every time the tab is shown. */
  open(): void
}

export type TabName = 'map' | 'jobs' | 'vehicles' | 'settings'

const ICONS: Record<TabName, IconName> = { map: 'map', jobs: 'briefcase', vehicles: 'car', settings: 'sliders' }
const PARAMETER = 'panel'

/** A panel over the city. Only the map covers it. The open tab is in the address, so it can be shared and survives a reload. */
export class Menu {
  readonly content: HTMLDialogElement
  /** Called with whether it has just been opened or closed. */
  onToggle: (isOpen: boolean) => void = () => {}
  private readonly buttons = new Map<TabName, HTMLButtonElement>()
  private readonly page = element('div', { className: 'menu-page' })
  private readonly tabs: Record<TabName, MenuTab>
  private tab: TabName = 'jobs'

  constructor(tabs: Record<TabName, MenuTab>) {
    this.tabs = tabs
    for (const name of Object.keys(tabs) as TabName[]) {
      this.buttons.set(name, element('button', { onclick: () => this.open(name) }, icon(ICONS[name]), element('span', {}, text(name))))
    }
    this.content = element(
      'dialog',
      { className: 'menu', onclose: () => this.finishClosing() },
      element(
        'nav',
        { className: 'menu-tabs' },
        ...this.buttons.values(),
        element('button', { className: 'menu-close', onclick: () => this.close(), ariaLabel: text('close'), title: text('close') }, icon('close')),
      ),
      this.page,
    )
    this.content.addEventListener('click', ({ target }) => {
      if (target === this.content) this.close()
    })
    this.content.addEventListener('keydown', ({ code, target }) => {
      if (code === 'KeyM' && !(target instanceof HTMLInputElement && target.type === 'search')) this.close()
    })
  }

  get isOpen(): boolean {
    return this.content.open
  }

  get coversCity(): boolean {
    return this.isOpen && this.tab === 'map'
  }

  /** The last tab used, unless another one is asked for. */
  open(name = this.tab) {
    const wasOpen = this.isOpen
    this.tab = name
    if (!wasOpen) this.content.showModal()
    for (const [tab, button] of this.buttons) {
      if (tab === name) {
        button.setAttribute('aria-current', 'page')
        button.focus({ focusVisible: false } as FocusOptions)
      } else button.removeAttribute('aria-current')
    }
    this.content.dataset.tab = name
    this.page.replaceChildren(this.tabs[name].content)
    this.tabs[name].open()
    this.rememberInAddress(name)
    document.body.classList.add('menu-open')
    if (!wasOpen) this.onToggle(true)
  }

  close() {
    this.content.close()
  }

  openFromAddress() {
    const name = new URLSearchParams(location.search).get(PARAMETER)
    if (name && name in this.tabs) this.open(name as TabName)
  }

  private finishClosing() {
    document.body.classList.remove('menu-open')
    this.rememberInAddress(undefined)
    this.onToggle(false)
  }

  private rememberInAddress(name: TabName | undefined) {
    const address = new URL(location.href)
    if (name) address.searchParams.set(PARAMETER, name)
    else address.searchParams.delete(PARAMETER)
    history.replaceState(null, '', address)
  }
}
