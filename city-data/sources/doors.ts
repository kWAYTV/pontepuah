import { unzipSync } from 'fflate'
import { fromUtm, type Point } from '../geography/projection.ts'
import { download } from './download.ts'

const SERVICE = 'https://www.catastro.hacienda.gob.es/INSPIRE/Addresses/36'
const MUNICIPALITIES = ['36900-PONTEVEDRA', '36041-POIO', '36058-VILABOA']

/** A street number, and the building it belongs to. */
export interface Door extends Point {
  street: string
  number: number
  reference: string
}

/** Every street number the Cadastre knows. */
export async function readDoors(): Promise<Door[]> {
  const archives = await Promise.all(
    MUNICIPALITIES.map((municipality) => {
      const code = municipality.slice(0, 5)
      return download(`addresses-${code}.zip`, `${SERVICE}/${municipality}/A.ES.SDGC.AD.${code}.zip`)
    }),
  )
  return archives.flatMap((archive) => {
    const files = unzipSync(archive)
    const list = Object.keys(files).find((name) => name.endsWith('.gml'))
    if (!list) throw new Error('The Cadastre archive has no addresses')
    return doorsOf(Buffer.from(files[list]).toString('latin1'))
  })
}

function doorsOf(gml: string): Door[] {
  const names = /<AD:ThoroughfareName gml:id="([^"]+)">[\s\S]*?<GN:text>(.*?)<\/GN:text>/g
  const streets = new Map([...gml.matchAll(names)].map(([, id, name]) => [id, name.trim()]))
  return [...gml.matchAll(/<AD:Address gml:id="([^"]+)">([\s\S]*?)<\/AD:Address>/g)].flatMap(([, id, address]) => {
    const street = [...address.matchAll(/xlink:href="#([^"]+)"/g)].map(([, part]) => streets.get(part)).find(Boolean)
    const number = Number(address.match(/<AD:designator>(\d+)/)?.[1])
    const position = address.match(/<gml:pos>([\d.]+) ([\d.]+)/)
    if (!street || !number || !position) return []
    return [{ street, number, reference: id.split('.').at(-1)!, ...fromUtm(Number(position[1]), Number(position[2])) }]
  })
}
