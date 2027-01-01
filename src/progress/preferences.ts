/** One setting, remembered in the browser. */
export function preference<T>(name: string, fallback: T) {
  const key = `pontepuah-${name}`
  let value = fallback
  try {
    value = JSON.parse(localStorage.getItem(key) ?? 'null') ?? fallback
  } catch {
    // Unreadable or forbidden storage: use the default.
  }
  return {
    get: () => value,
    set(next: T) {
      value = next
      try {
        localStorage.setItem(key, JSON.stringify(next))
      } catch {
        // The setting lasts until the page closes.
      }
    },
  }
}
