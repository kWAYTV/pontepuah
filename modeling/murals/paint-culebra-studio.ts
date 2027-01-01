import { join } from 'node:path'
import sharp from 'sharp'
import { randomFrom } from './random.ts'

type Spot = [x: number, y: number]

/** The mural covers the whole front of the shop, 8.58 m by 5.42 m. Its points count from the top of the painted part, on the left. */
const WIDTH = 1304
const HEIGHT = 798
const ABOVE = 26
const SCALE = 1.5
/** The opening of the door cuts the fire in two. */
const FIRES = [{ left: 0, right: 166, top: 430 }, { left: 612, right: 660, top: 545 }]

const random = randomFrom(4)
const between = (low: number, high: number) => low + (high - low) * random()
const polygon = (points: Spot[], look: string) => `<polygon points="${points.map((point) => point.join(',')).join(' ')}" ${look}/>`

/** Yellow with a white heart, like the lightning of old comics. */
function bolt(edge: Spot[], heart: Spot[]): string {
  return polygon(edge, 'fill="#f4d312" stroke="#8f7a06" stroke-width="2"') + polygon(heart, 'fill="#fffbe0" filter="url(#soft)"')
}

function lightning(): string {
  const spikes: Spot[][] = [
    [[640, 262], [676, 232], [684, 282], [748, 284], [700, 352], [742, 344], [690, 408], [650, 424]],
    [[650, 424], [782, 392], [776, 412], [690, 440], [744, 430], [700, 468], [652, 482]],
    [[652, 478], [716, 508], [654, 528]],
    [[650, 560], [722, 594], [656, 628]],
  ]
  return [
    ...spikes.map((spike) => polygon(spike, 'fill="#f4d312" stroke="#8f7a06" stroke-width="2"')),
    polygon([[650, 300], [700, 298], [670, 352], [694, 352], [658, 400]], 'fill="#fffbe0" filter="url(#soft)"'),
    polygon([[138, 470], [148, 426], [160, 452], [166, 412], [166, 480]], 'fill="#f4d312"'),
    bolt([[1304, 200], [1258, 220], [1214, 264], [1078, 300], [1066, 322], [1000, 352], [1100, 376], [1116, 346], [1304, 312]], [[1304, 236], [1224, 282], [1092, 314], [1076, 346], [1304, 288]]),
    bolt([[650, 546], [738, 566], [762, 544], [840, 566], [880, 600], [836, 596], [764, 570], [742, 584], [652, 562]], [[690, 558], [740, 573], [764, 555], [836, 578], [764, 563], [742, 578]]),
    bolt([[1036, 546], [1304, 552], [1304, 676], [1040, 626], [1018, 656], [930, 626]], [[1060, 568], [1304, 578], [1304, 632], [1030, 598], [1008, 622], [980, 614]]),
  ].join('')
}

/** Puffs of a cartoon explosion, from dark red behind to yellow in front. */
function fire({ left, right, top }: (typeof FIRES)[number], i: number): string {
  const tones = ['#8e2410', '#d9480f', '#f27a12', '#fbb416', '#ffe45c']
  const puffs = tones.flatMap((tone, depth) =>
    Array.from({ length: Math.ceil((right - left) / 7) + 6 }, () => {
      const size = between(20, 40) * (1 - depth * 0.15)
      const [x, y] = [between(left, right), between(top + 24 + depth * 14, HEIGHT)]
      return { y: y + depth * 12, mark: `<circle cx="${x}" cy="${y}" r="${size}" fill="${tone}"/><path d="M${x - size * 0.8} ${y + size * 0.5}A${size} ${size} 0 0 0 ${x + size * 0.85} ${y + size * 0.45}" fill="none" stroke="#7c1d0c" stroke-width="2.5" opacity=".6"/>` }
    }),
  )
  puffs.sort((a, b) => a.y - b.y)
  return `<clipPath id="fire${i}"><rect x="${left}" y="0" width="${right - left}" height="${HEIGHT}"/></clipPath>
    <g clip-path="url(#fire${i})"><rect x="${left}" y="${top + 60}" width="${right - left}" height="${HEIGHT}" fill="#c23a10"/>${puffs.map(({ mark }) => mark).join('')}</g>`
}

const SKULL = 'M772 346C770 322 786 312 812 311C842 302 876 312 902 318C936 308 980 314 1004 326C1040 344 1068 372 1092 394C1160 424 1240 464 1304 520L1304 552L1176 549C1140 520 1090 480 1052 484C1036 470 1016 452 990 440C960 428 930 412 900 404C862 388 820 398 794 404C780 388 772 368 772 346Z'

/** Overlapping scales, bigger towards the neck, each with its light from above. */
function scales(): string {
  const marks = []
  for (let row = 0; row < 15; row++) {
    for (let i = 0; i < 27; i++) {
      const along = i / 26
      const size = 11 + along * 20
      const x = 772 + i * 21 + (row % 2) * 10
      const y = 300 + along * 118 + row * (13 + along * 7)
      marks.push(`<path d="M${x - size} ${y}Q${x - size * 0.7} ${y + size * 1.15} ${x + size * 0.35} ${y + size * 1.05}Q${x + size * 1.1} ${y + size * 0.5} ${x + size} ${y - size * 0.3}Q${x} ${y - size * 0.9} ${x - size} ${y}Z" fill="url(#scale)" stroke="#07140d" stroke-width="2.6"/>
        <path d="M${x - size * 0.6} ${y - size * 0.02}Q${x} ${y - size * 0.55} ${x + size * 0.62} ${y - size * 0.22}" fill="none" stroke="#9dc08c" stroke-width="${1.6 + along}" opacity=".55"/>`)
    }
  }
  return marks.join('')
}

/** The plates along the lip, one after the other. */
function lip(points: Spot[], size: number, tone: string): string {
  return points.map(([x, y], i) => `<ellipse cx="${x}" cy="${y}" rx="${size * (1 + (i % 2) * 0.12)}" ry="${size * 0.82}" fill="${tone}" stroke="#2b2410" stroke-width="2.4"/><ellipse cx="${x - size * 0.2}" cy="${y - size * 0.3}" rx="${size * 0.45}" ry="${size * 0.25}" fill="#fff8d8" opacity=".6"/>`).join('')
}

function belly(): string {
  const plates = Array.from({ length: 11 }, (_, i) => {
    const x = 1050 + i * 13
    return `<path d="M${x} ${470 + i * 5.5}Q${x + 34} ${484 + i * 5} ${x + 36} ${549}L${x + 18} ${549}Q${x + 14} ${500 + i * 4} ${x - 8} ${478 + i * 5.5}Z" fill="${i % 2 ? '#d8c98a' : '#efe3ad'}" stroke="#4a3f1c" stroke-width="2.4"/>`
  })
  return `<path d="M1040 470L1060 466C1110 480 1160 520 1180 549L1050 549C1060 520 1056 490 1040 470Z" fill="#cdbd7c"/>${plates.join('')}`
}

function mouth(): string {
  const folds = Array.from({ length: 17 }, (_, i) => {
    const x = 826 + i * 9
    return `<path d="M${x} ${424 + i * 2.2}C${x + 4} ${500 + i * 2} ${x - 16 + i * 2} ${570 - i} ${834 + i * 6} ${650 - i * 4}" fill="none" stroke="${i % 3 ? '#e0708a' : '#4b0717'}" stroke-width="${i % 3 ? 3.5 : 6}" opacity=".7"/>`
  })
  const outline = 'M796 400C812 396 860 388 900 404C946 420 984 446 984 470C984 520 964 560 936 594C912 624 890 648 862 660C834 664 818 650 822 620C840 580 842 530 826 480C812 450 800 426 796 400Z'
  return `<clipPath id="throat"><path d="${outline}"/></clipPath><path d="${outline}" fill="url(#mouth)" stroke="#1c0208" stroke-width="5"/>
    <g clip-path="url(#throat)">${folds.join('')}</g><ellipse cx="872" cy="590" rx="27" ry="14" transform="rotate(-42 872 590)" fill="#1c0208" stroke="#e58a9e" stroke-width="5"/>`
}

function tongue(): string {
  const line = 'M868 634C836 640 838 676 830 712C820 750 776 758 754 726'
  return `<path d="${line}" fill="none" stroke="#2c0410" stroke-width="27" stroke-linecap="round"/><path d="${line}" fill="none" stroke="#c23a58" stroke-width="20" stroke-linecap="round"/>
    <path d="M864 632C832 640 834 676 825 708" fill="none" stroke="#f09aac" stroke-width="5" stroke-linecap="round"/>
    <path d="M764 740C752 730 744 718 732 716M762 736C752 720 752 708 746 700" fill="none" stroke="#c23a58" stroke-width="7" stroke-linecap="round"/>`
}

function jaw(): string {
  const plates: Spot[] = [[1030, 500], [1034, 522], [1022, 542], [1004, 558], [986, 574], [970, 592], [954, 610], [938, 628], [920, 646], [900, 660], [878, 670], [856, 672]]
  return `<path d="M984 470C988 520 966 562 936 596C908 630 884 652 858 664C880 680 916 670 942 648C974 616 1000 586 1034 556C1056 530 1054 490 1040 466C1022 448 1000 440 980 444Z" fill="url(#jaw)" stroke="#2b2410" stroke-width="3"/>${lip(plates, 14, '#dccb92')}`
}

function fang(x: number, y: number, length: number): string {
  return `<path d="M${x - 9} ${y}C${x - 10} ${y + length * 0.5} ${x - 2} ${y + length * 0.8} ${x + 8} ${y + length}C${x + 12} ${y + length * 0.6} ${x + 12} ${y + length * 0.3} ${x + 9} ${y}Z" fill="#fdfbee" stroke="#2b2410" stroke-width="2.5"/>`
}

function eye(x: number, y: number, size: number): string {
  return `<ellipse cx="${x}" cy="${y}" rx="${size * 1.5}" ry="${size * 1.25}" fill="#c9b96f" stroke="#07140d" stroke-width="4"/><circle cx="${x}" cy="${y}" r="${size}" fill="#e9eef0" stroke="#07140d" stroke-width="3"/>
    <circle cx="${x}" cy="${y}" r="${size * 0.62}" fill="#6d8792"/><ellipse cx="${x}" cy="${y}" rx="${size * 0.28}" ry="${size * 0.58}" fill="#05080a"/><circle cx="${x + size * 0.3}" cy="${y - size * 0.35}" r="${size * 0.2}" fill="#fff"/>
    <path d="M${x - size * 1.8} ${y - size * 0.7}Q${x} ${y - size * 2} ${x + size * 1.9} ${y - size * 0.5}" fill="none" stroke="#0b2013" stroke-width="9" stroke-linecap="round"/>`
}

function snake(): string {
  const upperLip: Spot[] = [[800, 398], [824, 394], [850, 392], [876, 396], [902, 402], [928, 410], [954, 422], [978, 434], [1002, 448], [1024, 466]]
  return `${belly()}${mouth()}${jaw()}${tongue()}
    <clipPath id="skull"><path d="${SKULL}"/></clipPath><path d="${SKULL}" fill="#0c2115"/><g clip-path="url(#skull)">${scales()}<path d="M772 300H1270V330C1100 330 900 300 772 330Z" fill="#d8e8b0" opacity=".16"/></g><path d="${SKULL}" fill="none" stroke="#050d08" stroke-width="5"/>
    <path d="M776 364C790 372 800 388 794 404C782 396 776 380 776 364Z" fill="#a5473c"/>${lip(upperLip, 15, '#b9ab62')}
    ${fang(806, 404, 60)}${fang(848, 398, 70)}${eye(848, 352, 13)}${eye(962, 350, 17)}<ellipse cx="792" cy="342" rx="7" ry="5" fill="#050d08"/>`
}

const picture = `<svg xmlns="http://www.w3.org/2000/svg" width="${WIDTH * SCALE}" height="${(HEIGHT + ABOVE) * SCALE}" viewBox="0 ${-ABOVE} ${WIDTH} ${HEIGHT + ABOVE}">
  <defs>
    <linearGradient id="scale" x2="0.3" y2="1"><stop offset="0" stop-color="#5f8f62"/><stop offset=".5" stop-color="#28553a"/><stop offset="1" stop-color="#0c2115"/></linearGradient>
    <linearGradient id="mouth" x2="0.4" y2="1"><stop offset="0" stop-color="#4b0717"/><stop offset=".5" stop-color="#a3203f"/><stop offset="1" stop-color="#d8607c"/></linearGradient>
    <linearGradient id="jaw" x2="1" y2="0"><stop offset="0" stop-color="#f4ead0"/><stop offset="1" stop-color="#c7b47e"/></linearGradient>
    <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
  </defs>
  <rect y="${-ABOVE}" width="100%" height="100%" fill="#26272c"/>${FIRES.map(fire).join('')}${lightning()}${snake()}</svg>`

// It hangs in the shade of the flats above, where the game darkens it once more.
await sharp(Buffer.from(picture)).modulate({ brightness: 1.15, saturation: 1.1 }).webp({ quality: 86 }).toFile(join(import.meta.dirname, 'culebra-studio.webp'))
