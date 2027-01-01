import { element } from '../interface/element.ts'
import { text } from '../language/text.ts'

const SOURCES = [
  { name: '© OpenStreetMap contributors, ODbL 1.0', href: 'https://www.openstreetmap.org/copyright' },
  { name: '© Dirección General del Catastro, INSPIRE Buildings, CC BY 4.0', href: 'https://www.catastro.hacienda.gob.es/webinspire/index.html' },
  { name: '© Instituto Geográfico Nacional, MDT02, MDSn, PNOA, CC BY 4.0', href: 'https://www.ign.es' },
  { name: 'three.js, MIT', href: 'https://threejs.org' },
  { name: 'Overpass, SIL OFL 1.1', href: 'https://overpassfont.org' },
]

export function creditsDialog(): HTMLDialogElement {
  const dialog = element(
    'dialog',
    { className: 'credits' },
    element('h2', {}, text('credits')),
    element(
      'ul',
      {},
      ...SOURCES.map(({ name, href }) => element('li', {}, element('a', { href, target: '_blank', rel: 'noopener' }, name))),
    ),
    element('button', { className: 'button', onclick: () => dialog.close() }, text('close')),
  )
  return dialog
}
