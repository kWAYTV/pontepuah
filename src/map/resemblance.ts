/** What people write in Spanish for names that are in Galician. */
const GALICIAN: Record<string, string[]> = {
  calle: ['rua'],
  plaza: ['praza'],
  puente: ['ponte'],
  iglesia: ['igrexa', 'basilica', 'capela'],
  jardines: ['xardins'],
  ayuntamiento: ['concello'],
}
/** Articles and prepositions, which change with the language. */
const SHORT = 3
const LETTERS_PER_MISTAKE = 4

/** How many letters of a name are wrong in what someone wrote, or undefined when it is too different. */
export function mistakesIn(name: string, words: string[]): number | undefined {
  const nameWords = name.split(/\s+/)
  const meant = words.filter((word) => word.length > SHORT)
  const mistakes = meant.map((word) => {
    const fewest = Math.min(...[word, ...(GALICIAN[word] ?? [])].flatMap((option) => nameWords.map((other) => differences(option, other))))
    return fewest <= Math.floor(word.length / LETTERS_PER_MISTAKE) ? fewest : Infinity
  })
  const total = mistakes.reduce((sum, count) => sum + count, 0)
  return meant.length > 0 && total < Infinity ? total : undefined
}

/** Names can go on after what someone wrote. */
function differences(word: string, other: string): number {
  return other.length < word.length ? Infinity : [...word].filter((letter, i) => letter !== other[i]).length
}
