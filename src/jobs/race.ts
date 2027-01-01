import { text } from '../language/text.ts'
import type { Stop } from './errand.ts'
import type { JobOffer } from './job-offer.ts'

const START = { name: 'Praza de España', x: -245, z: -55 }
const BRIDGES = [
  { name: 'Ponte da Barca', x: -709, z: -234 },
  { name: 'Ponte das Correntes', x: -330, z: -620 },
  { name: 'Ponte de Santiago', x: 217, z: -420 },
  { name: 'Ponte dos Tirantes', x: 633, z: -400 },
]

export function offerRace(): JobOffer {
  const checkpoint = (place: typeof START, task: string): Stop => ({ ...place, task, radius: 16, mustStop: false })
  return {
    x: START.x,
    z: START.z,
    heading: 0,
    state: 'waiting',
    from: START.name,
    plan: {
      kind: 'race',
      stops: [
        ...BRIDGES.map((bridge) => checkpoint(bridge, text('raceCheckpoint', { place: bridge.name }))),
        checkpoint(START, text('raceFinish', { place: START.name })),
      ],
      pay: 60,
    },
  }
}
