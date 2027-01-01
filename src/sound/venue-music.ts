const BEAT = 60 / 124
const STEPS_PER_BEAT = 4
const STEP = BEAT / STEPS_PER_BEAT
const LOOKAHEAD = 0.35
const BASS = [55, 0, 55, 82.4, 0, 55, 0, 65.4, 55, 0, 55, 98, 0, 82.4, 0, 73.4]
const CHORDS = [[220, 261.6, 329.6], [174.6, 220, 261.6], [261.6, 329.6, 392], [196, 246.9, 293.7]]

/** How a venue sounds from where the player is. */
export interface Loudness {
  /** From 0 to 1. */
  volume: number
  /** Through walls only the bass is heard. */
  isInside: boolean
}

/** House music made on the spot, so that no song has to be downloaded or paid for. */
export class VenueMusic {
  private readonly context: AudioContext
  private readonly walls: BiquadFilterNode
  private readonly volume: GainNode
  private readonly noise: AudioBuffer
  private step = 0
  private nextAt = 0

  constructor(context: AudioContext, output: AudioNode) {
    this.context = context
    this.walls = context.createBiquadFilter()
    this.walls.type = 'lowpass'
    this.volume = context.createGain()
    this.volume.gain.value = 0
    this.walls.connect(this.volume).connect(output)
    this.noise = context.createBuffer(1, context.sampleRate / 10, context.sampleRate)
    const samples = this.noise.getChannelData(0)
    for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1
  }

  update({ volume, isInside }: Loudness) {
    const now = this.context.currentTime
    this.volume.gain.setTargetAtTime(volume, now, 0.25)
    this.walls.frequency.setTargetAtTime(isInside ? 9000 : 240, now, 0.15)
    if (volume === 0) {
      this.nextAt = 0
      return
    }
    if (this.nextAt < now) this.nextAt = now + 0.05
    while (this.nextAt < now + LOOKAHEAD) {
      this.play(this.step++, this.nextAt)
      this.nextAt += STEP
    }
  }

  private play(step: number, at: number) {
    const inBeat = step % STEPS_PER_BEAT
    const bar = Math.floor(step / 16)
    if (inBeat === 0) this.kick(at)
    if (inBeat === 2) this.hiss(at, 0.09, 0.09)
    if (step % 8 === 4) this.hiss(at, 0.16, 0.14)
    const bass = BASS[step % 16]
    if (bass) this.tone('sawtooth', bass, at, STEP * 0.9, 0.16)
    if (step % 16 === 3 || step % 16 === 6 || step % 16 === 11) {
      for (const note of CHORDS[Math.floor(bar / 2) % CHORDS.length]) this.tone('square', note * 2, at, 0.12, 0.022)
    }
  }

  private kick(at: number) {
    const drum = this.tone('sine', 130, at, 0.24, 0.65)
    drum.frequency.exponentialRampToValueAtTime(42, at + 0.12)
  }

  private hiss(at: number, volume: number, length: number) {
    const source = this.context.createBufferSource()
    source.buffer = this.noise
    const bright = this.context.createBiquadFilter()
    bright.type = 'highpass'
    bright.frequency.value = 5500
    source.connect(bright).connect(this.fading(at, length, volume))
    source.start(at)
    source.stop(at + length)
  }

  private tone(type: OscillatorType, frequency: number, at: number, length: number, volume: number): OscillatorNode {
    const tone = this.context.createOscillator()
    tone.type = type
    tone.frequency.setValueAtTime(frequency, at)
    tone.connect(this.fading(at, length, volume))
    tone.start(at)
    tone.stop(at + length)
    return tone
  }

  private fading(at: number, length: number, volume: number): GainNode {
    const envelope = this.context.createGain()
    envelope.gain.setValueAtTime(volume, at)
    envelope.gain.exponentialRampToValueAtTime(0.001, at + length)
    envelope.connect(this.walls)
    return envelope
  }
}
