import type { IconName } from '../interface/icons.ts'
import { text } from '../language/text.ts'
import type { JobKind } from './errand.ts'
import type { JobOffer } from './job-offer.ts'

export const JOB_ICONS: Record<JobKind, IconName> = { taxi: 'car', delivery: 'bag', race: 'flag' }

/** What the player would do, in a few words. */
export function describeOffer({ plan }: JobOffer): string {
  if (plan.kind === 'race') return text('race')
  return text(plan.kind === 'taxi' ? 'offerTaxi' : 'offerDelivery', { place: plan.stops[0].name })
}
