import type { HorizonFile, LandFile, LandmarkRecord, PlaceRecord, StreetsFile, TileFile } from '../../city-format/city.ts'

async function read<T>(name: string): Promise<T> {
  const response = await fetch(`${import.meta.env.BASE_URL}city/${name}.json?v=${__CITY_VERSION__}`)
  if (!response.ok) throw new Error(`city/${name} answered ${response.status}`)
  return response.json()
}

export const readStreets = () => read<StreetsFile>('streets')
export const readLand = () => read<LandFile>('land')
export const readPlaces = () => read<PlaceRecord[]>('places')
export const readLandmarks = () => read<LandmarkRecord[]>('landmarks')
export const readHorizon = () => read<HorizonFile>('horizon')
export const readTile = (column: number, row: number) => read<TileFile>(`tiles/${column}-${row}`)
