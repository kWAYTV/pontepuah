import type { Notices } from '../hud/notices.ts'
import { text } from '../language/text.ts'

const PARAMETER = 'at'

export function sharedPlace(): { x: number; z: number } | undefined {
  const [x, z] = (new URLSearchParams(location.search).get(PARAMETER) ?? '').split(',').map(Number)
  return Number.isFinite(x) && Number.isFinite(z) ? { x, z } : undefined
}

/** Opens the phone's share sheet, or copies the link on computers. */
export async function sharePlace(x: number, z: number, notices: Notices) {
  const address = new URL(location.pathname, location.origin)
  address.searchParams.set(PARAMETER, `${Math.round(x)},${Math.round(z)}`)
  try {
    if (matchMedia('(pointer: coarse)').matches && navigator.share) await navigator.share({ url: address.href })
    else {
      await navigator.clipboard.writeText(address.href)
      notices.show(text('linkCopied'))
    }
  } catch {
    // The player closed the share sheet.
  }
}
