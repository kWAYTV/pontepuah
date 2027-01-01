import type { Tags } from '../sources/openstreetmap.ts'

/** Whether each side has a pavement, for the sides the map says something about. */
export interface SidewalkTags {
  left?: boolean
  right?: boolean
}

export function readSidewalks(tags: Tags): SidewalkTags {
  const { left, right } = drawn(tags)
  return tags.oneway === '-1' ? { left: right, right: left } : { left, right }
}

function drawn(tags: Tags): SidewalkTags {
  const all = tags.sidewalk
  const both = isThere(tags['sidewalk:both']) ?? (all === 'both' || all === 'separate' || all === 'yes' ? true : isNone(all) ? false : undefined)
  const hasOneSide = all === 'left' || all === 'right'
  return {
    left: isThere(tags['sidewalk:left']) ?? (hasOneSide ? all === 'left' : both),
    right: isThere(tags['sidewalk:right']) ?? (hasOneSide ? all === 'right' : both),
  }
}

function isThere(value: string | undefined): boolean | undefined {
  return value === undefined ? undefined : !isNone(value)
}

function isNone(value: string | undefined): boolean {
  return value === 'no' || value === 'none'
}
