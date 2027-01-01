/** 9.5 becomes 9:30. */
export function formatHour(hour: number): string {
  return formatClock(hour * 60)
}

/** 95 becomes 1:35. */
export function formatClock(seconds: number): string {
  const whole = Math.floor(seconds)
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, '0')}`
}
