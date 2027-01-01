import type { TileParts, TileReply, TileRequest } from './tile-message.ts'

/** Shares tile requests between workers. */
export class TileLoader {
  private readonly workers: Worker[]
  private next = 0

  constructor(workerCount: number, onReady: (parts: TileParts) => void, onFailed: (column: number, row: number) => void) {
    this.workers = Array.from({ length: workerCount }, () => {
      const worker = new Worker(new URL('./tile-worker.ts', import.meta.url), { type: 'module' })
      worker.onmessage = ({ data }: MessageEvent<TileReply>) => {
        if ('parts' in data) onReady(data.parts)
        else onFailed(data.failed.column, data.failed.row)
      }
      return worker
    })
  }

  request(request: TileRequest) {
    this.workers[this.next].postMessage(request)
    this.next = (this.next + 1) % this.workers.length
  }
}
