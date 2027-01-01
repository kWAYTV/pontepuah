import { existsSync } from 'node:fs'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'

const CACHE = join(import.meta.dirname, '../../.cache')

/** Downloads once and keeps the raw file outside the repository and the published site. */
export async function download(name: string, url: string, init?: RequestInit): Promise<Buffer> {
  const path = join(CACHE, name)
  if (existsSync(path)) return readFile(path)

  const response = await fetch(url, { signal: AbortSignal.timeout(120_000), ...init })
  if (!response.ok) throw new Error(`${url} answered ${response.status}`)
  const body = Buffer.from(await response.arrayBuffer())
  await mkdir(dirname(path), { recursive: true })
  await writeFile(path, body)
  return body
}
