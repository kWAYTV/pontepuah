import { preference } from '../progress/preferences.ts'
import { es } from './es.ts'
import { gl } from './gl.ts'

export type TextKey = keyof typeof gl
export type Language = 'gl' | 'es'

export const LANGUAGES: Record<Language, string> = { gl: 'Galego', es: 'Castellano' }

const language = preference<Language>('language', navigator.language.startsWith('gl') ? 'gl' : 'es')
const texts = { gl, es }

export function currentLanguage(): Language {
  return language.get()
}

export function changeLanguage(next: Language) {
  language.set(next)
  location.reload()
}

/** Fills in `{name}` with the matching value. */
export function text(key: TextKey, values: Record<string, string | number> = {}): string {
  return texts[language.get()][key].replace(/\{(\w+)\}/g, (_, name: string) => String(values[name]))
}
