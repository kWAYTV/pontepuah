import type { Action, Controls } from './controls.ts'

const ACTIONS: Record<string, Action> = {
  KeyE: 'enter',
  KeyF: 'accept',
  Space: 'jump',
  KeyH: 'horn',
  KeyV: 'camera',
  KeyM: 'map',
  KeyR: 'recover',
  Escape: 'menu',
}

const SCROLLING_KEYS = new Set(['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'])

export function listenToKeyboard(controls: Controls) {
  const held = new Set<string>()
  const apply = () => {
    const isHeld = (...codes: string[]) => (codes.some((code) => held.has(code)) ? 1 : 0)
    controls.moveX = isHeld('KeyD', 'ArrowRight') - isHeld('KeyA', 'ArrowLeft')
    controls.moveY = isHeld('KeyW', 'ArrowUp') - isHeld('KeyS', 'ArrowDown')
    controls.isRunning = held.has('ShiftLeft') || held.has('ShiftRight')
    controls.isBraking = held.has('Space')
  }

  window.addEventListener('keydown', (event) => {
    if (isInMenu(event) || isTyping(event) || event.ctrlKey || event.metaKey || event.altKey) return
    if (SCROLLING_KEYS.has(event.code) && !isOnButton(event)) event.preventDefault()
    if (!event.repeat && ACTIONS[event.code]) controls.press(ACTIONS[event.code])
    held.add(event.code)
    apply()
  })
  window.addEventListener('keyup', (event) => {
    held.delete(event.code)
    apply()
  })
  window.addEventListener('blur', () => {
    held.clear()
    apply()
  })
}

/** The menu handles its own keys. */
function isInMenu({ target }: KeyboardEvent): boolean {
  return target instanceof Element && target.closest('dialog[open]') !== null
}

function isTyping({ target }: KeyboardEvent): boolean {
  return target instanceof HTMLInputElement && target.type !== 'range'
}

function isOnButton({ target }: KeyboardEvent): boolean {
  return target instanceof HTMLButtonElement
}
