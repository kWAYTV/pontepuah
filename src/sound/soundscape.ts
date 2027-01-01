import { isPatrol } from '../driving/vehicle-catalog.ts'
import type { Vehicle } from '../driving/vehicle.ts'
import { VenueMusic, type Loudness } from './venue-music.ts'

const ENGINE_IDLE = 46
const ENGINE_RANGE = 120
const GEARS = 4
const RAIN_VOLUME = 0.09

/** Engine, horn, rain, rewards and the music of the venues, all made on the spot instead of downloaded. */
export class Soundscape {
  private readonly context = new AudioContext()
  private readonly master = this.context.createGain()
  private readonly engine = this.context.createOscillator()
  private readonly engineVolume = this.context.createGain()
  private readonly rainVolume = this.context.createGain()

  private readonly venueMusic = new VenueMusic(this.context, this.master)

  constructor(isOn: boolean) {
    this.master.gain.value = isOn ? 1 : 0
    this.master.connect(this.context.destination)
    this.startEngine()
    this.startRain()
  }

  setOn(isOn: boolean) {
    this.master.gain.setTargetAtTime(isOn ? 1 : 0, this.context.currentTime, 0.05)
  }

  update(vehicle: Vehicle | undefined, wetness: number, venue: Loudness) {
    this.venueMusic.update(venue)
    const now = this.context.currentTime
    const isElectric = vehicle?.kind === 'scooter'
    const revs = vehicle ? revsOf(vehicle) : 0
    this.engine.frequency.setTargetAtTime((isElectric ? 170 : ENGINE_IDLE) + revs * ENGINE_RANGE, now, 0.08)
    this.engineVolume.gain.setTargetAtTime(vehicle ? (isElectric ? revs * 0.02 : 0.05 + revs * 0.06) : 0, now, 0.12)
    this.rainVolume.gain.setTargetAtTime(wetness * RAIN_VOLUME, now, 0.5)
  }

  horn(vehicle: Vehicle | undefined) {
    if (vehicle && isPatrol(vehicle.kind)) return this.siren()
    for (const frequency of [392, 494]) this.beep(frequency, 0, 0.35, 0.07, 'sawtooth')
  }

  /** The two notes of a patrol car, three times. */
  private siren() {
    for (let i = 0; i < 6; i++) this.beep(i % 2 === 0 ? 660 : 880, i * 0.32, 0.32, 0.06, 'square')
  }

  reward() {
    ;[523, 659, 784].forEach((frequency, i) => this.beep(frequency, i * 0.09, 0.22, 0.12, 'triangle'))
  }

  /** Someone hit by a vehicle at this speed, in metres per second, or falling over. */
  thud(speed: number) {
    const now = this.context.currentTime
    const volume = Math.min(0.12 + speed * 0.03, 0.5)
    const body = this.context.createOscillator()
    const envelope = this.context.createGain()
    body.frequency.setValueAtTime(130, now)
    body.frequency.exponentialRampToValueAtTime(42, now + 0.16)
    envelope.gain.setValueAtTime(volume, now)
    envelope.gain.exponentialRampToValueAtTime(0.001, now + 0.24)
    body.connect(envelope).connect(this.master)
    body.start(now)
    body.stop(now + 0.25)
  }

  private beep(frequency: number, delay: number, length: number, volume: number, type: OscillatorType) {
    const start = this.context.currentTime + delay
    const tone = this.context.createOscillator()
    const envelope = this.context.createGain()
    tone.type = type
    tone.frequency.value = frequency
    envelope.gain.setValueAtTime(0, start)
    envelope.gain.linearRampToValueAtTime(volume, start + 0.02)
    envelope.gain.setValueAtTime(volume, start + length * 0.6)
    envelope.gain.linearRampToValueAtTime(0, start + length)
    tone.connect(envelope).connect(this.master)
    tone.start(start)
    tone.stop(start + length)
  }

  private startEngine() {
    const muffler = this.context.createBiquadFilter()
    muffler.type = 'lowpass'
    muffler.frequency.value = 420
    this.engine.type = 'sawtooth'
    this.engineVolume.gain.value = 0
    this.engine.connect(muffler).connect(this.engineVolume).connect(this.master)
    this.engine.start()
  }

  private startRain() {
    const noise = this.context.createBuffer(1, this.context.sampleRate * 2, this.context.sampleRate)
    const samples = noise.getChannelData(0)
    for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1
    const source = this.context.createBufferSource()
    source.buffer = noise
    source.loop = true
    const softener = this.context.createBiquadFilter()
    softener.type = 'bandpass'
    softener.frequency.value = 2400
    softener.Q.value = 0.4
    this.rainVolume.gain.value = 0
    source.connect(softener).connect(this.rainVolume).connect(this.master)
    source.start()
  }
}

/** Rises within each gear and drops when changing up. */
function revsOf({ forwardSpeed, spec }: Vehicle): number {
  const position = Math.min(Math.abs(forwardSpeed) / spec.topSpeed, 0.999) * GEARS
  const gear = Math.floor(position)
  return gear === 0 ? position : 0.35 + (position - gear) * 0.65
}
