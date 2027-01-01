import type { Controls } from './controls.ts'

const RADIANS_PER_PIXEL = 0.006

/** Dragging the city looks around, with a finger or the mouse. The cursor stays free for the buttons. */
export function listenToDragging(canvas: HTMLCanvasElement, controls: Controls) {
  let pointer: { id: number; x: number; y: number } | undefined
  canvas.addEventListener('pointerdown', ({ pointerId, clientX, clientY }) => {
    if (pointer) return
    pointer = { id: pointerId, x: clientX, y: clientY }
    canvas.setPointerCapture(pointerId)
  })
  canvas.addEventListener('pointermove', ({ pointerId, clientX, clientY }) => {
    if (pointer?.id !== pointerId) return
    controls.lookX += (clientX - pointer.x) * RADIANS_PER_PIXEL
    controls.lookY += (clientY - pointer.y) * RADIANS_PER_PIXEL
    pointer = { id: pointerId, x: clientX, y: clientY }
  })
  canvas.addEventListener('lostpointercapture', ({ pointerId }) => {
    if (pointer?.id === pointerId) pointer = undefined
  })
  canvas.addEventListener('contextmenu', (event) => event.preventDefault())
}
