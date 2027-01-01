import { currentLanguage } from './text.ts'

/** Rounded to what someone walking or driving cares about. */
export function formatDistance(metres: number): string {
  if (metres < 995) return `${Math.round(metres / 10) * 10} m`
  return `${(metres / 1000).toLocaleString(currentLanguage(), { maximumFractionDigits: 1 })} km`
}
