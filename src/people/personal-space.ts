/** Pushes `a` a little further from `b` when they are too close. */
export function separate(a: { x: number; z: number }, b: { x: number; z: number }, space: number, push: (x: number, z: number) => void) {
  const [dx, dz] = [a.x - b.x, a.z - b.z]
  if (Math.abs(dx) > space || Math.abs(dz) > space) return
  const distance = Math.hypot(dx, dz) || 0.01
  const overlap = space - distance
  if (overlap > 0) push((dx / distance) * overlap * 0.2, (dz / distance) * overlap * 0.2)
}
