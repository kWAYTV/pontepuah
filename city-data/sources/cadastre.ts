import { unzipSync } from 'fflate'
import { download } from './download.ts'

const SERVICE = 'https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/36'

/** The municipalities the area reaches: the far bank of the river is Poio, and the south edge is Vilaboa. */
const MUNICIPALITIES = [
  { name: 'pontevedra', file: '36900-PONTEVEDRA/A.ES.SDGC.BU.36900.zip' },
  { name: 'poio', file: '36041-POIO/A.ES.SDGC.BU.36041.zip' },
  { name: 'vilaboa', file: '36058-VILABOA/A.ES.SDGC.BU.36058.zip' },
]

export interface CadastreBuilding {
  reference: string
  use: string
  year: number
}

export interface CadastrePart {
  reference: string
  floors: number
  /** Outer ring first, then courtyards. Easting and northing pairs. */
  rings: number[][]
}

export interface Cadastre {
  buildings: Map<string, CadastreBuilding>
  parts: CadastrePart[]
}

export async function readCadastre(): Promise<Cadastre> {
  const cadastre: Cadastre = { buildings: new Map(), parts: [] }
  const archives = await Promise.all(
    MUNICIPALITIES.map(({ name, file }) => download(`cadastre-${name}.zip`, `${SERVICE}/${file}`)),
  )
  for (const archive of archives) addMunicipality(cadastre, unzipSync(archive))
  return cadastre
}

function addMunicipality({ buildings, parts }: Cadastre, archive: Record<string, Uint8Array>) {
  const read = (suffix: string) => {
    const name = Object.keys(archive).find((file) => file.endsWith(suffix))
    if (!name) throw new Error(`The Cadastre archive has no ${suffix}`)
    return Buffer.from(archive[name]).toString('latin1')
  }

  for (const member of members(read('.building.gml'))) {
    const reference = text(member, 'localId')
    buildings.set(reference, {
      reference,
      use: text(member, 'currentUse'),
      year: Number(text(member, 'beginning').slice(0, 4)) || 0,
    })
  }

  for (const member of members(read('.buildingpart.gml'))) {
    const floors = Number(text(member, 'numberOfFloorsAboveGround'))
    if (floors < 1) continue
    for (const patch of member.split('<gml:PolygonPatch').slice(1)) {
      const rings = [...patch.matchAll(/<gml:posList[^>]*>([^<]+)/g)].map((match) => match[1].trim().split(/\s+/).map(Number))
      parts.push({ reference: text(member, 'localId').replace(/_part\d+$/, ''), floors, rings })
    }
  }
}

function members(gml: string): string[] {
  return gml.split('<gml:featureMember>').slice(1)
}

function text(member: string, tag: string): string {
  return member.match(new RegExp(`:${tag}[^>]*>([^<]*)<`))?.[1] ?? ''
}
