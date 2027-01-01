import { paintFor } from '../driving/paint.ts'
import { photographVehicles } from '../driving/vehicle-pictures.ts'
import { Vehicle } from '../driving/vehicle.ts'
import type { Notices } from '../hud/notices.ts'
import type { JobBoard } from '../jobs/job-board.ts'
import { describeOffer } from '../jobs/job-words.ts'
import { CityMap } from '../map/city-map.ts'
import type { MapPainter } from '../map/map-painter.ts'
import { JobsTab } from '../menu/jobs-tab.ts'
import { Menu } from '../menu/menu.ts'
import { type Settings, SettingsTab } from '../menu/settings-tab.ts'
import { VehiclesTab } from '../menu/vehicles-tab.ts'
import type { Guide } from '../navigation/guide.ts'
import type { Place } from '../places/place.ts'
import type { Progress } from '../progress/progress.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import { sharePlace } from './share-place.ts'
import type { World } from './world.ts'

interface MenuParts {
  world: World
  streets: StreetNetwork
  places: Place[]
  painter: MapPainter
  guide: Guide
  board: JobBoard
  progress: Progress
  parrotCount: number
  notices: Notices
  settings: Settings
}

/** Connects what the player chooses in the menu with what happens in the city. */
export function createMenu(parts: MenuParts): Menu {
  const { world, streets, places, painter, guide, board, progress, parrotCount, notices, settings } = parts
  const { player } = world
  const menu = new Menu({
    map: new CityMap(painter, streets, places, player, guide, board, {
      travelTo(x, z) {
        world.appearAt(x, z)
        menu.close()
      },
      share: (x, z) => void sharePlace(x, z, notices),
    }),
    jobs: new JobsTab(board, player, progress, parrotCount, (offer) => {
      guide.choose({ name: describeOffer(offer), x: offer.x, z: offer.z })
      menu.close()
    }),
    vehicles: new VehiclesTab(progress, () => photographVehicles(world.models), (kind) => {
      player.drive(new Vehicle(kind, paintFor(kind), player.x, player.z, player.heading))
      world.appearAt(player.x, player.z)
      menu.close()
    }),
    settings: new SettingsTab(settings),
  })
  return menu
}
