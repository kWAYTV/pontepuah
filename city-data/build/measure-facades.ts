import { fromUtm } from '../geography/projection.ts'
import { isInsideArea } from '../../city-format/area.ts'
import { readCadastre } from '../sources/cadastre.ts'
import { measureFacadeColors } from '../sources/facade-colors.ts'

/** Goes outwards from A Peregrina, so the center is finished first. Can be stopped and run again. */
const { parts } = await readCadastre()
const distances = new Map<string, number>()
for (const { reference, rings } of parts) {
  const { x, z } = fromUtm(rings[0][0], rings[0][1])
  if (isInsideArea(x, z)) distances.set(reference, Math.hypot(x, z))
}
await measureFacadeColors([...distances].sort((a, b) => a[1] - b[1]).map(([reference]) => reference))
