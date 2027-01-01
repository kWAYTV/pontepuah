import { Controls } from '../controls/controls.ts'
import { listenToDragging } from '../controls/drag-look.ts'
import { Gamepad } from '../controls/gamepad.ts'
import { listenToKeyboard } from '../controls/keyboard.ts'
import { TouchControls } from '../controls/touch-controls.ts'
import type { Hud } from '../hud/hud.ts'
import type { JobGivers } from '../jobs/job-givers.ts'
import type { Menu } from '../menu/menu.ts'
import type { Minimap } from '../map/minimap.ts'
import type { Beacon } from '../navigation/beacon.ts'
import type { Guide } from '../navigation/guide.ts'
import type { Progress } from '../progress/progress.ts'
import type { Soundscape } from '../sound/soundscape.ts'
import type { Activities } from './activities.ts'
import type { Resolution } from './resolution.ts'
import type { World } from './world.ts'

const LONGEST_FRAME = 1 / 15
const SECONDS_BETWEEN_SAVES = 4
/** The share of the surroundings that must be ready before going out. */
const NEARBY_SHARE = 0.4

export interface GameParts {
  world: World
  jobGivers: JobGivers
  hud: Hud
  menu: Menu
  minimap: Minimap
  guide: Guide
  beacon: Beacon
  activities: Activities
  progress: Progress
  resolution: Resolution
}

/** Moves everything forward, frame by frame. */
export class Game {
  readonly touch: TouchControls
  private readonly controls: Controls
  /** What moves the player before the game starts: nothing. */
  private readonly nobody = new Controls()
  sound: Soundscape | undefined
  private readonly gamepad = new Gamepad()
  private readonly parts: GameParts
  private isPlaying = false
  private lastFrame = performance.now()
  private sinceSave = 0

  constructor(canvas: HTMLCanvasElement, controls: Controls, parts: GameParts) {
    this.parts = parts
    this.controls = controls
    this.touch = new TouchControls(controls)
    parts.menu.onToggle = (isOpen) => this.pause(isOpen)
    listenToKeyboard(controls)
    listenToDragging(canvas, controls)
  }

  run() {
    const fitWindow = () => this.parts.world.resize(innerWidth, innerHeight)
    window.addEventListener('resize', fitWindow)
    fitWindow()
    this.parts.world.renderer.setAnimationLoop((now: number) => this.frame(now))
  }

  /** Resolves when the closest tiles are on screen. */
  surroundingsLoaded(showProgress: (fraction: number) => void): Promise<void> {
    return new Promise((resolve) => {
      const check = () => {
        const fraction = Math.min(this.parts.world.city.progress / NEARBY_SHARE, 1)
        showProgress(fraction)
        if (fraction === 1) resolve()
        else setTimeout(check, 100)
      }
      check()
    })
  }

  play(sound: Soundscape) {
    this.sound = sound
    this.parts.activities.onReward = () => sound.reward()
    for (const { falls } of [this.parts.world.crowd, this.parts.jobGivers]) falls.onHit = (speed) => sound.thud(speed)
    this.parts.menu.openFromAddress()
    this.isPlaying = true
    this.controls.release()
    this.parts.hud.content.hidden = false
    this.touch.content.hidden = !matchMedia('(pointer: coarse)').matches
  }

  private pause(isPaused: boolean) {
    this.controls.release()
    if (!isPaused) {
      if (document.activeElement instanceof HTMLElement) document.activeElement.blur()
      return
    }
    const { daylight, venueLoudness } = this.parts.world
    this.sound?.update(undefined, daylight.wetness.value, venueLoudness)
  }

  private frame(now: number) {
    const elapsed = Math.max((now - this.lastFrame) / 1000, 0)
    const seconds = Math.min(elapsed, LONGEST_FRAME)
    this.lastFrame = now
    const { world, menu, resolution } = this.parts
    if (menu.isOpen) {
      this.controls.release()
      if (!menu.coversCity) this.showCityBehindMenu(seconds)
      return
    }
    if (this.isPlaying) this.updateGame(seconds)
    world.update(seconds, this.isPlaying ? this.controls : this.nobody)
    world.render()
    if (this.isPlaying && !document.hidden) resolution.update(elapsed)
  }

  /** Nothing moves, but the light follows the settings. */
  private showCityBehindMenu(seconds: number) {
    this.parts.world.updateSky(seconds)
    this.parts.world.render()
  }

  private updateGame(seconds: number) {
    const { controls, sound } = this
    const { world, jobGivers, hud, menu, minimap, guide, beacon, activities, progress } = this.parts
    const { player } = world
    this.gamepad.update(seconds, controls)
    if (controls.take('map')) {
      hud.firstSteps.hasOpenedMap = true
      menu.open('map')
    }
    if (controls.take('menu')) menu.open()
    if (controls.take('accept')) activities.takeJob()
    if (controls.take('horn')) sound?.horn(player.vehicle)

    activities.update(seconds)
    jobGivers.update(seconds, activities.board.people, player)
    guide.update(seconds, player)
    beacon.show(guide.destination, activities.stopRadius)
    minimap.update(seconds, player, world.camera.yaw, guide, activities.board)
    hud.update(seconds, player, activities.board, progress.euros, controls.lookX !== 0)
    this.touch.update(player.vehicle !== undefined, player.canEnterVehicle)
    sound?.update(player.vehicle, world.daylight.wetness.value, world.venueLoudness)

    this.sinceSave += seconds
    if (this.sinceSave < SECONDS_BETWEEN_SAVES) return
    this.sinceSave = 0
    progress.rememberPosition(player.x, player.z)
  }
}
