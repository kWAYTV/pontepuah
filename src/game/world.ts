import { createBarrierMaterial } from '../barriers/barrier-material.ts'
import { ACESFilmicToneMapping, MeshLambertMaterial, PCFShadowMap, Scene, WebGLRenderer } from 'three'
import { createFacadeMaterial } from '../buildings/facade-material.ts'
import { WallCollisions } from '../buildings/wall-collisions.ts'
import { ChaseCamera } from '../camera/chase-camera.ts'
import { CityStream } from '../tiles/city-stream.ts'
import { Fleet } from '../driving/fleet.ts'
import { Headlights } from '../driving/headlights.ts'
import { StrikingVehicles } from '../falls/striking-vehicles.ts'
import { Footing } from '../ground/footing.ts'
import { Horizon } from '../ground/horizon.ts'
import { Terrain } from '../ground/terrain.ts'
import { Water } from '../ground/water.ts'
import { venueLoudness } from '../landmarks/venue-loudness.ts'
import { LandmarkFloors } from '../landmarks/landmark-floors.ts'
import { Cellars } from '../landmarks/cellars.ts'
import { LandmarkInsides } from '../landmarks/landmark-insides.ts'
import { LandmarkRooms } from '../landmarks/landmark-rooms.ts'
import { Landmarks } from '../landmarks/landmarks.ts'
import { ModelLibrary } from '../models/model-library.ts'
import { Crowd } from '../people/crowd.ts'
import { ParkedCars } from '../parking/parked-cars.ts'
import { Patrons } from '../people/patrons.ts'
import { type PeopleData, readPeople } from '../people/people-file.ts'
import type { Place } from '../places/place.ts'
import { PlaceSigns } from '../places/place-signs.ts'
import { Player } from '../player/player.ts'
import { PlayerFigure } from '../player/player-figure.ts'
import { Daylight } from '../sky/daylight.ts'
import { Rain } from '../sky/rain.ts'
import { SkyDome } from '../sky/sky-dome.ts'
import { Sun } from '../sky/sun.ts'
import { StreetFurniture } from '../streets/street-furniture.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import { Traffic } from '../traffic/traffic.ts'
import { Forest } from '../trees/forest.ts'
import type { Controls } from '../controls/controls.ts'
import type { HorizonFile, LandmarkRecord } from '../../city-format/city.ts'
import type { Loudness } from '../sound/venue-music.ts'
import type { Quality } from './quality.ts'

export interface CityData {
  streets: StreetNetwork
  places: Place[]
  landmarks: LandmarkRecord[]
  horizon: HorizonFile
}

/** Everything that exists in the city and moves with time. */
export class World {
  readonly scene = new Scene()
  readonly renderer: WebGLRenderer
  readonly camera: ChaseCamera
  readonly player: Player
  readonly city: CityStream
  readonly sun: Sun
  readonly rain: Rain
  readonly terrain: Terrain
  readonly models: ModelLibrary
  readonly daylight: Daylight
  readonly walls: WallCollisions
  readonly footing: Footing
  readonly people: PeopleData
  private readonly sky: SkyDome
  private readonly water: Water
  readonly crowd: Crowd
  readonly striking: StrikingVehicles
  private readonly traffic: Traffic
  private readonly landmarks: Landmarks
  private readonly insides: LandmarkInsides
  private readonly rooms: LandmarkRooms
  private readonly patrons: Patrons
  private readonly open: LandmarkRecord[]
  private readonly furniture: StreetFurniture
  private readonly parkedCars: ParkedCars
  private readonly fleet: Fleet
  private readonly figure: PlayerFigure
  private readonly headlights: Headlights
  private readonly signs: PlaceSigns

  static async create(
    canvas: HTMLCanvasElement,
    city: CityData,
    quality: Quality,
  ) {
    const models = new ModelLibrary()
    const daylight = new Daylight()
    const [furniture, fleet, people] = await Promise.all([StreetFurniture.load(models, daylight, quality.detailDistance), Fleet.load(models, daylight, quality.cars + quality.detailedParkedCars), readPeople(quality.peoplePicture)])
    return new World(canvas, city, quality, daylight, models, furniture, fleet, people)
  }

  private constructor(
    canvas: HTMLCanvasElement,
    { streets, places, landmarks, horizon }: CityData,
    quality: Quality,
    daylight: Daylight,
    models: ModelLibrary,
    furniture: StreetFurniture,
    fleet: Fleet,
    people: PeopleData,
  ) {
    const terrain = new Terrain(horizon)
    this.renderer = createRenderer(canvas, quality)
    this.terrain = terrain
    this.models = models
    this.fleet = fleet
    this.furniture = furniture
    this.daylight = daylight
    const walls = new WallCollisions()
    this.walls = walls
    this.people = people
    const cellars = new Cellars(landmarks)
    const footing = new Footing(terrain, streets, new LandmarkFloors(landmarks), cellars)
    this.footing = footing
    this.rooms = new LandmarkRooms(landmarks)
    this.open = landmarks.filter(({ rooms }) => rooms)
    const distantHills = new Horizon(terrain)

    this.sun = new Sun(this.scene, daylight, quality.shadowPixels, quality.viewDistance)
    this.sky = new SkyDome(daylight)
    this.rain = new Rain(daylight, quality.raindrops)
    this.water = new Water(daylight)
    this.striking = new StrikingVehicles(fleet)
    this.crowd = new Crowd(this.scene, { streets, footing, walls }, people, this.striking, quality.people)
    this.traffic = new Traffic(streets, terrain, this.crowd, quality.cars)
    this.parkedCars = new ParkedCars(walls, quality.detailedParkedCars)
    this.player = new Player(footing, walls, streets, this.traffic, this.parkedCars)
    this.figure = new PlayerFigure(this.scene, people, this.rooms)
    this.headlights = new Headlights(daylight)
    this.signs = new PlaceSigns(places, streets, terrain)
    this.camera = new ChaseCamera(walls, terrain, this.rooms, quality.viewDistance * 2.5)
    this.city = new CityStream(
      terrain,
      walls,
      distantHills,
      this.parkedCars,
      furniture,
      {
        facade: createFacadeMaterial(daylight),
        bridge: new MeshLambertMaterial({ vertexColors: true }),
        barrier: createBarrierMaterial(),
        forest: new Forest(quality.trees),
        daylight,
        cellars,
        anisotropy: Math.min(this.renderer.capabilities.getMaxAnisotropy(), 8),
      },
      quality,
    )
    this.landmarks = new Landmarks(landmarks, models, walls, quality.viewDistance, quality.detailDistance)
    this.insides = new LandmarkInsides(this.open, models)
    this.patrons = new Patrons(this.open, this.rooms, people)
    this.scene.add(this.landmarks, this.insides, this.patrons)
    this.scene.add(this.city, distantHills, this.water, this.sky, this.rain, this.headlights, this.signs, fleet, this.parkedCars, furniture)
  }

  update(seconds: number, controls: Controls) {
    const { player } = this
    this.city.update(player.x, player.z)
    if (this.terrain.isLoaded(player.x, player.z)) player.update(seconds, controls, this.camera.yaw)
    if (seconds > 0) this.striking.update(this.movingVehicles(), seconds, player)
    this.crowd.update(seconds, player)
    if (player.vehicle) player.vehicle.takeRecoil(this.striking.of(player.vehicle))
    this.traffic.update(seconds, player)
    this.landmarks.showNear(player.x, player.z)
    this.insides.showNear(player.x, player.z)
    this.patrons.update(seconds, player, this.daylight.night.value > 0.5)
    this.furniture.update(player.x, player.z)
    this.parkedCars.update(player.x, player.z)
    this.fleet.draw(this.visibleVehicles(), player.x, player.z)
    this.figure.update(seconds, player)
    this.headlights.update(player.vehicle)
    this.signs.update(seconds, player.x, player.z)
    this.camera.update(seconds, controls, player)
    this.updateSky(seconds)
  }

  /** The light and the weather, which also change while the menu is open. */
  updateSky(seconds: number) {
    const { player } = this
    this.sun.update(seconds, player.x, player.y, player.z)
    this.sky.update(seconds)
    this.water.update(seconds)
    const { x, y, z } = this.camera.position
    this.rain.update(seconds, this.camera.position)
    if (this.rooms.at(x, y, z)) this.rain.visible = false
  }

  get venueLoudness(): Loudness {
    return venueLoudness(this.open, this.rooms, this.player)
  }

  /** Puts the player on the closest street. */
  appearAt(x: number, z: number) {
    this.player.moveTo(x, z)
    this.camera.snapTo(this.player)
  }

  render() {
    this.renderer.render(this.scene, this.camera)
  }

  resize(width: number, height: number) {
    this.renderer.setSize(width, height, false)
    this.camera.aspect = width / height
    this.camera.updateProjectionMatrix()
  }

  private *movingVehicles() {
    yield* this.player.vehicles
    yield* this.traffic.poses()
  }

  private *visibleVehicles() {
    yield* this.movingVehicles()
    yield* this.parkedCars.poses()
  }
}

function createRenderer(canvas: HTMLCanvasElement, { shadowPixels }: Quality): WebGLRenderer {
  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' })
  renderer.toneMapping = ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.05
  renderer.shadowMap.enabled = shadowPixels > 0
  renderer.shadowMap.type = PCFShadowMap
  return renderer
}
