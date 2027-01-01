import type { LatLon } from '../geography/projection.ts'
import { download } from './download.ts'

const BOUNDS = '42.405,-8.677,42.456,-8.610'

const QUERY = `[out:json][timeout:100][bbox:${BOUNDS}];
(
  way[highway];
  node[highway=crossing];
  nwr[natural~"^(water|coastline|wood|scrub|heath|grassland|beach|sand|wetland|mud)$"];
  nwr[landuse];
  nwr[leisure~"^(park|garden|pitch|playground|stadium|sports_centre|marina|track)$"];
  nwr[amenity=parking];
  nwr[place=square];
  way[waterway];
  node[natural=tree];
  way[natural=tree_row];
  way[building];
  way[barrier];
  node[barrier~"gate|entrance|bollard"];
  way[man_made=pier];
  nwr[name][amenity];
  nwr[name][shop];
  nwr[name][tourism];
  nwr[name][historic];
  nwr[name][office];
  nwr[name][railway=station];
);
out geom;`

const OBJECTS_QUERY = `[out:json][timeout:90][bbox:${BOUNDS}];
(
  node[highway~"^(bus_stop|traffic_signals)$"];
  node[amenity~"^(bench|waste_basket|recycling|bicycle_parking)$"];
  nwr[amenity=fountain];
  node[barrier=bollard];
  nwr[historic~"^(wayside_cross|memorial)$"];
  nwr[tourism=artwork];
  nwr[building=granary];
);
out geom;`

export type Tags = Record<string, string>

interface Member {
  type: string
  role: string
  geometry?: (LatLon | null)[]
}

export interface MapElement {
  type: 'node' | 'way' | 'relation'
  id: number
  tags?: Tags
  lat?: number
  lon?: number
  nodes?: number[]
  geometry?: LatLon[]
  bounds?: { minlat: number; minlon: number; maxlat: number; maxlon: number }
  members?: Member[]
}

export function readOpenStreetMap(): Promise<MapElement[]> {
  return ask('openstreetmap.json', QUERY)
}

/** Benches, bus stops, stone crosses and the like. */
export function readStreetObjects(): Promise<MapElement[]> {
  return ask('street-objects.json', OBJECTS_QUERY)
}

async function ask(name: string, query: string): Promise<MapElement[]> {
  const body = await download(name, 'https://overpass-api.de/api/interpreter', {
    method: 'POST',
    headers: { 'user-agent': 'city-data-builder/1.0' },
    body: new URLSearchParams({ data: query }),
  })
  return JSON.parse(body.toString()).elements
}
