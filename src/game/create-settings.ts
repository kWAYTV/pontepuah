import type { Settings } from '../menu/settings-tab.ts'
import { preference } from '../progress/preferences.ts'
import { type QualityLevel, suggestQuality } from './quality.ts'
import type { World } from './world.ts'

export const qualityPreference = preference<QualityLevel>('quality', suggestQuality())
export const soundPreference = preference('sound', true)

export function createSettings({ rain, sun }: World, onSoundChange: (isOn: boolean) => void): Settings {
  return {
    quality: {
      get: qualityPreference.get,
      set(level) {
        qualityPreference.set(level)
        location.reload()
      },
    },
    sound: {
      get: soundPreference.get,
      set(isOn) {
        soundPreference.set(isOn)
        onSoundChange(isOn)
      },
    },
    rain: {
      get: () => rain.isRaining,
      set(isOn) {
        rain.isRaining = isOn
      },
    },
    hour: {
      get: () => sun.hour,
      set(hour) {
        sun.hour = hour
      },
    },
  }
}
