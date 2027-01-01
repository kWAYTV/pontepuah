import { createHash } from 'node:crypto'
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { defineConfig } from 'vite'

const DATA_FOLDERS = ['public/city', 'public/city/tiles', 'public/models', 'public/people']

export default defineConfig({
  define: { __CITY_VERSION__: JSON.stringify(cityVersion()) },
  build: { target: 'es2022', chunkSizeWarningLimit: 900 },
  worker: { format: 'es' },
})

/** Changes with the city's data and models, which browsers cache forever. */
function cityVersion(): string {
  const hash = createHash('sha256')
  for (const folder of DATA_FOLDERS.filter((path) => existsSync(path))) {
    for (const file of readdirSync(folder, { withFileTypes: true })) {
      if (file.isFile()) hash.update(file.name).update(readFileSync(`${folder}/${file.name}`))
    }
  }
  return hash.digest('hex').slice(0, 10)
}
