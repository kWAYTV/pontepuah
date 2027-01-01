import { join } from 'node:path'
import sharp from 'sharp'
import { Graffiti } from './graffiti.ts'
import { randomFrom } from './random.ts'

type Spot = [x: number, y: number]
const SKIN: [string, string, string] = ['#7c4a2f', '#d29a70', '#ffe3c2']
const ORANGE = '#c8612a'

/** The DJ with the golden record, and to the right of them the sign that goes over the door. */
function front(): string {
  const [painting, sign, height] = [2.35, 1.65, 2.8]
  const width = painting + sign
  const g = new Graffiti(height, 400)
  const random = randomFrom(29)
  const steel: [string, string] = [ORANGE, '#4a4b50']
  const clutter = [
    g.boombox(0.04, 1.62, 0.5, -8, ['#9b9ca0', '#3c3d42']), g.boombox(0.02, 1.2, 0.46, 6, steel), g.cassette(0.05, 0.95, 0.34, -10, steel), g.cassette(0.1, 0.66, 0.36, 9, ['#a9a9ac', '#3a3b40']),
    g.cassette(0.02, 0.36, 0.32, -6, steel), g.boombox(1.62, 1.5, 0.66, 7, ['#a5a6aa', '#3f4045']), g.boombox(1.72, 1.04, 0.56, -9, steel), g.record(1.98, 2.05, 0.3, 0.17, -12, ['#0c0c0e', '#303136', '#c8c9ce']),
    g.cassette(1.9, 0.82, 0.36, 14, steel),
  ]
  const sparks = Array.from({ length: 60 }, () => `<circle cx="${g.px(1.1 + random() * 1.2)}" cy="${g.py(0.1 + random() * 1.2)}" r="${1 + random() * 5}" fill="#f0a63a" opacity="${0.25 + random() * 0.6}"/>`)
  const shirt: Spot[] = [[0.5, 0.62], [0.42, 1.05], [0.5, 1.42], [0.72, 1.66], [0.98, 1.68], [1.22, 1.6], [1.38, 1.42], [1.3, 1.24], [1.12, 1.16], [1.06, 0.86], [0.98, 0.6]]
  const folds: Spot[][] = [[[0.6, 1.5], [0.72, 1.28], [0.7, 0.9]], [[0.84, 1.58], [0.92, 1.34], [0.86, 1.0]], [[1.02, 1.5], [1.14, 1.34], [1.08, 1.2]], [[0.52, 1.2], [0.6, 0.96], [0.58, 0.74]], [[1.2, 1.52], [1.24, 1.38], [1.18, 1.26]]]
  const person = [
    g.blob(shirt, `fill="url(#shirt)" stroke="${ORANGE}" stroke-width="${g.size(0.02)}"`),
    ...folds.map((fold, i) => g.line(fold, i % 2 ? '#dfe5ea' : '#3b424b', 0.03, 'opacity=".55"')),
    // The arm over the decks, and the other hand on the record.
    g.hand([1.22, 1.38], [1.66, 1.38], [[[1.84, 1.34], [1.98, 1.22]], [[1.86, 1.3], [1.96, 1.14]], [[1.82, 1.26], [1.9, 1.08]], [[1.76, 1.24], [1.8, 1.08]]], 0.062, SKIN),
    g.hand([1.2, 1.02], [1.5, 0.98], [[[1.72, 0.96], [1.92, 0.8]], [[1.7, 0.9], [1.84, 0.68]], [[1.62, 0.84], [1.7, 0.6]], [[1.52, 0.82], [1.55, 0.6]], [[1.4, 0.86], [1.3, 0.72]]], 0.08, SKIN),
    g.blob([[1.02, 1.5], [1.3, 1.5], [1.42, 1.32], [1.28, 1.2], [1.06, 1.24]], `fill="url(#shirt)" stroke="#1b1e22" stroke-width="${g.size(0.014)}"`),
    // Head bent over the decks, with the cap over the eyes.
    g.blob([[0.86, 1.66], [0.84, 1.9], [0.98, 2.04], [1.24, 1.98], [1.34, 1.82], [1.3, 1.66], [1.18, 1.56], [0.98, 1.56]], `fill="url(#face)" stroke="#140c08" stroke-width="${g.size(0.014)}"`),
    g.line([[1.06, 1.76], [1.16, 1.78]], '#1a0f0a', 0.028), g.line([[1.22, 1.76], [1.3, 1.77]], '#1a0f0a', 0.024), g.line([[1.18, 1.74], [1.22, 1.66], [1.17, 1.65]], '#6a3b24', 0.016), g.line([[1.1, 1.6], [1.2, 1.6]], '#4a2216', 0.02),
    g.blob([[0.8, 1.88], [0.84, 2.1], [1.04, 2.22], [1.28, 2.16], [1.38, 1.98], [1.12, 1.9]], `fill="url(#cap)" stroke="#120c07" stroke-width="${g.size(0.016)}"`),
    g.line([[1.04, 2.21], [1.08, 2.04], [1.1, 1.92]], '#3a2c1b', 0.012),
    g.blob([[0.98, 1.92], [1.3, 2.0], [1.58, 1.84], [1.6, 1.74], [1.38, 1.8], [1.14, 1.82]], `fill="#4b3a25" stroke="#120c07" stroke-width="${g.size(0.016)}"`),
    g.line([[0.82, 1.98], [0.9, 2.2], [1.1, 2.27]], '#26272b', 0.045), `<ellipse cx="${g.px(0.87)}" cy="${g.py(1.83)}" rx="${g.size(0.085)}" ry="${g.size(0.12)}" fill="#1c1d20" stroke="#8c8d92" stroke-width="${g.size(0.018)}"/>`,
  ]
  const record = g.record(1.32, 0.46, 0.88, 0.4, 4, ['#4a2f08', '#c2881d', '#fff2b0'])
  const [deck, arm, ...rest] = person
  const defs = `<linearGradient id="wall" x2="0" y2="1"><stop offset="0" stop-color="#b9bab6"/><stop offset=".3" stop-color="#77787a"/><stop offset=".55" stop-color="#26262a"/><stop offset="1" stop-color="#121115"/></linearGradient>
    <linearGradient id="shirt" x1="0" x2="1" y2="1"><stop offset="0" stop-color="#c3cbd2"/><stop offset=".5" stop-color="#8b96a1"/><stop offset="1" stop-color="#454d57"/></linearGradient>
    <linearGradient id="face" x1="1" x2="0" y1="1" y2="0"><stop offset="0" stop-color="#d9a078"/><stop offset=".6" stop-color="#8a5436"/><stop offset="1" stop-color="#3a2016"/></linearGradient>
    <linearGradient id="cap" x2="1" y2="1"><stop offset="0" stop-color="#8c7350"/><stop offset=".6" stop-color="#5d4a30"/><stop offset="1" stop-color="#2f2416"/></linearGradient>`
  const overDoor = [
    `<rect x="${g.px(painting)}" width="${g.size(sign)}" height="100%" fill="#17171b"/>`, g.skyline(painting, width - 0.1, 0.35, 1.02, '#26272d', random),
    ...Array.from({ length: 40 }, () => `<circle cx="${g.px(painting + 0.1 + random() * 1.4)}" cy="${g.py(0.12 + random() * 0.8)}" r="${2 + random() * 9}" fill="${ORANGE}" opacity="${0.2 + random() * 0.5}"/>`),
    g.word('Groove', { x: painting + 0.24, y: 0.44, size: 0.235, climb: 0.05 }, 0.058, ['#f4f2ec', '#101014', ORANGE]),
    g.word('the', { x: painting + 0.07, y: 0.72, size: 0.1, climb: 0.05 }, 0.022, ['#f4f2ec', '#101014', ORANGE]),
    g.word('House', { x: painting + 0.66, y: 0.1, size: 0.16, climb: 0.05 }, 0.04, ['#f4f2ec', '#101014', ORANGE]),
  ]
  const art = `<rect width="100%" height="100%" fill="url(#wall)"/>${g.skyline(0.05, 2.35, 1.5, 2.62, '#3c3d41', random)}${g.skyline(-0.05, 2.35, 1.4, 2.35, '#1b1b1f', random)}${clutter.join('')}
    <rect width="100%" height="100%" fill="url(#wall)" opacity=".12"/>${deck}${arm}${record}${sparks.join('')}${rest.join('')}${overDoor.join('')}`
  return svg(g, width, height, defs, art)
}

/** The long wall of the dance floor, and then the one at its end. */
function inside(): string {
  const [long, end, height] = [12.2, 5.1, 2.75]
  const width = long + end
  const g = new Graffiti(height, 190)
  const random = randomFrom(7)
  const grey: [string, string] = ['#0f1013', '#8d939c']
  const bubble = (x: number, y: number, r: number) => `<circle cx="${g.px(x)}" cy="${g.py(y)}" r="${g.size(r)}" fill="url(#bubble)" stroke="#14151a" stroke-width="${g.size(0.025)}"/>`
  const bubbles = Array.from({ length: 44 }, () => bubble(0.2 + random() * 11.8, 0.1 + random() * 2.5, 0.1 + random() * 0.24))
  const listener = (x: number, tall: number, coat: string) => [
    g.blob([[x - 0.48, 0], [x - 0.44, tall * 0.5], [x - 0.24, tall * 0.68], [x + 0.24, tall * 0.68], [x + 0.44, tall * 0.5], [x + 0.48, 0]], `fill="${coat}" stroke="#0d0e11" stroke-width="${g.size(0.03)}"`),
    g.blob([[x - 0.17, tall * 0.74], [x - 0.18, tall * 0.9], [x, tall * 0.99], [x + 0.18, tall * 0.9], [x + 0.16, tall * 0.74], [x, tall * 0.65]], `fill="#6d6a6c" stroke="#0d0e11" stroke-width="${g.size(0.02)}"`),
    g.blob([[x - 0.21, tall * 0.88], [x - 0.15, tall * 1.02], [x + 0.14, tall * 1.03], [x + 0.21, tall * 0.9], [x, tall * 0.92]], `fill="#23242a"`),
    g.line([[x - 0.09, tall * 0.83], [x - 0.03, tall * 0.83]], '#121216', 0.028), g.line([[x + 0.04, tall * 0.83], [x + 0.1, tall * 0.83]], '#121216', 0.028), g.line([[x - 0.05, tall * 0.73], [x + 0.06, tall * 0.73]], '#2a2024', 0.022),
    g.line([[x - 0.3, tall * 0.6], [x - 0.34, tall * 0.3], [x - 0.1, tall * 0.22]], '#c9ced6', 0.025, 'opacity=".45"'), g.line([[x, tall * 0.62], [x, 0.05]], '#14151a', 0.018),
  ]
  const bricks = Array.from({ length: 60 }, (_, i) => `<rect x="${g.px(long + 0.1 + (i % 6) * 0.27 + (Math.floor(i / 6) % 2) * 0.13)}" y="${g.py(0.5 + Math.floor(i / 6) * 0.15 + 0.13)}" width="${g.size(0.25)}" height="${g.size(0.13)}" fill="${random() > 0.5 ? '#b2452f' : '#8d3224'}" opacity="${0.6 + random() * 0.4}"/>`)
  const bursts = Array.from({ length: 16 }, (_, i) => {
    const [x, y, a] = [long + 2.9 + random() * 1.9, 0.5 + random() * 1.8, random() * 6.3]
    return g.blob([[x, y], [x + 0.5 * Math.cos(a), y + 0.4 * Math.sin(a)], [x + 0.55 * Math.cos(a + 0.5), y + 0.4 * Math.sin(a + 0.5)], [x + 0.25 * Math.cos(a + 1.3), y + 0.2 * Math.sin(a + 1.3)]], `fill="${['#e2562c', '#e9a32b', '#2f8fc4', '#7f3fa8', '#3aa17c'][i % 5]}" stroke="#15110f" stroke-width="${g.size(0.025)}"`)
  })
  const defs = `<linearGradient id="wall"><stop offset="0" stop-color="#3b3f49"/><stop offset=".3" stop-color="#6c7481"/><stop offset=".55" stop-color="#9a5a22"/><stop offset=".705" stop-color="#5a5f6a"/><stop offset="1" stop-color="#40333a"/></linearGradient>
    <radialGradient id="bubble" cx=".35" cy=".3"><stop offset="0" stop-color="#b9c0cb"/><stop offset=".6" stop-color="#69717e"/><stop offset="1" stop-color="#2b2f38"/></radialGradient>
    <linearGradient id="red" x2="0" y2="1"><stop offset="0" stop-color="#ff2a35" stop-opacity=".34"/><stop offset=".5" stop-color="#5a2bd0" stop-opacity=".16"/><stop offset="1" stop-color="#1a2cff" stop-opacity=".3"/></linearGradient>`
  const art = [
    `<rect width="100%" height="100%" fill="url(#wall)"/>`,
    ...bubbles,
    g.skyline(0, 3.6, 0, 1.9, '#1d2027', random), g.record(1.5, 1.72, 0.62, 0.8, 10, ['#14161b', '#4d535e', '#d5dae2']),
    ...listener(2.75, 1.95, '#4f5764'), g.boombox(3.35, 1.15, 0.95, -6, grey), ...listener(4.85, 2.1, '#39404c'), g.cassette(3.5, 0.35, 0.8, 8, grey),
    g.record(8.1, 1.2, 1.75, 0.92, -6, ['#08080a', '#1d1e23', '#8f95a1']),
    g.hand([7.3, 2.75], [7.55, 2.0], [[[7.35, 1.62], [7.3, 1.3]], [[7.52, 1.56], [7.5, 1.16]], [[7.68, 1.6], [7.7, 1.2]], [[7.84, 1.72], [7.92, 1.42]], [[7.3, 1.9], [7.08, 1.72]]], 0.13, SKIN),
    g.hand([8.9, 2.75], [8.75, 2.05], [[[8.5, 1.68], [8.4, 1.36]], [[8.68, 1.6], [8.64, 1.22]], [[8.86, 1.62], [8.88, 1.24]], [[9.02, 1.74], [9.12, 1.44]], [[9.08, 1.95], [9.34, 1.8]]], 0.13, SKIN),
    g.word('the', { x: 5.45, y: 2.1, size: 0.2, climb: 0.05 }, 0.05, ['#f5f3ee', '#101014', '#e7a13a']),
    g.word('Groove', { x: 6.1, y: 1.72, size: 0.56, climb: 0.05 }, 0.15, ['#f8f6f1', '#101014', '#e7a13a']),
    g.word('House', { x: 6.9, y: 0.22, size: 0.46, climb: 0.04 }, 0.15, ['#54432f', '#101014', '#f0cf8a']),
    g.word('House', { x: 10.05, y: 1.45, size: 0.4, climb: -0.03 }, 0.09, ['#e0273a', '#f6e9e4', '#3a0c12']),
    g.word('Groove', { x: 9.95, y: 0.5, size: 0.38, climb: 0.02 }, 0.09, ['#a9b2c0', '#14161b', '#3c424e']),
    ...bricks, ...bursts, g.record(long + 3.6, 1.35, 0.95, 0.72, -14, ['#150c12', '#56283f', '#ffc46b']), g.boombox(long + 1.9, 0.35, 0.95, -5, ['#1a1013', '#c9552d']),
    `<rect width="100%" height="100%" fill="url(#red)"/>`,
    ...Array.from({ length: 46 }, () => `<ellipse cx="${g.px(random() * width)}" cy="${g.py(random() * 1.8)}" rx="${g.size(0.1 + random() * 0.13)}" ry="${g.size(0.05 + random() * 0.05)}" fill="${['#5a7bff', '#ff4f74', '#63d0ff', '#c35cff'][Math.floor(random() * 4)]}" opacity=".45" filter="url(#soft)"/>`),
  ].join('')
  return svg(g, width, height, `${defs}<filter id="soft"><feGaussianBlur stdDeviation="5"/></filter>`, art)
}

function svg(g: Graffiti, width: number, height: number, defs: string, art: string): string {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.round(width * g.pixels)}" height="${Math.round(height * g.pixels)}"><defs>${defs}</defs>${art}</svg>`
}

const save = (picture: string, name: string) => sharp(Buffer.from(picture)).webp({ quality: 86 }).toFile(join(import.meta.dirname, name))
await Promise.all([save(front(), 'groove-house.webp'), save(inside(), 'groove-house-inside.webp')])
