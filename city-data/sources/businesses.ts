import { existsSync } from 'node:fs'
import { join } from 'node:path'
import { DuckDBInstance } from '@duckdb/node-api'
import { fromLatLon, type Point } from '../geography/projection.ts'

const BUCKET = 'overturemaps-us-west-2'
const CACHE = join(import.meta.dirname, '../../.cache')
const FILE = 'businesses-with-addresses.parquet'
const LEAST_CONFIDENCE = 0.6

export interface Business extends Point {
  name: string
  category: string
  address?: string
  /** From 0 to 1: how sure Overture is that it exists. */
  confidence: number
}

/** Overture Maps' free list of businesses, which is renewed every month and knows many more than the map does. */
export async function readBusinesses(): Promise<Business[]> {
  const database = await (await DuckDBInstance.create()).connect()
  await database.run(`SET file_search_path = '${CACHE.replaceAll('\\', '/')}'`)
  if (!existsSync(join(CACHE, FILE))) {
    await database.run(`INSTALL httpfs; LOAD httpfs; SET s3_region = 'us-west-2'`)
    await database.run(`COPY (
      SELECT names.primary AS name, basic_category AS category, confidence, operating_status AS status,
        addresses[1].freeform AS address,
        (bbox.xmin + bbox.xmax) / 2 AS lon, (bbox.ymin + bbox.ymax) / 2 AS lat
      FROM read_parquet('s3://${BUCKET}/release/${await newestRelease()}/theme=places/type=place/*')
      WHERE bbox.xmin BETWEEN -8.677 AND -8.612 AND bbox.ymin BETWEEN 42.407 AND 42.455
    ) TO '${join(CACHE, FILE).replaceAll('\\', '/')}'`)
  }
  const found = await database.runAndReadAll(`
    SELECT name, category, address, confidence, lat, lon FROM '${FILE}'
    WHERE confidence > ${LEAST_CONFIDENCE} AND category IS NOT NULL AND name IS NOT NULL
      AND coalesce(status, 'open') <> 'permanently_closed'
    ORDER BY confidence DESC, name`)
  return found.getRowObjectsJson().map(({ name, category, address, confidence, lat, lon }) => ({
    name: String(name),
    category: String(category),
    ...(address && { address: String(address) }),
    confidence: Number(confidence),
    ...fromLatLon({ lat: Number(lat), lon: Number(lon) }),
  }))
}

async function newestRelease(): Promise<string> {
  const response = await fetch(`https://${BUCKET}.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/`)
  const releases = [...(await response.text()).matchAll(/release\/([\d.-]+)\//g)].map((match) => match[1])
  if (releases.length === 0) throw new Error('Overture lists no releases')
  return releases.sort().at(-1)!
}
