import '@fontsource/overpass/latin-400.css'
import '@fontsource/overpass/latin-600.css'
import '@fontsource/overpass/latin-800.css'
import '../interface/base.css'
import { Soundscape } from '../sound/soundscape.ts'
import { Welcome } from '../welcome/welcome.ts'
import { createGame } from './create-game.ts'
import { soundPreference } from './create-settings.ts'

const canvas = document.querySelector<HTMLCanvasElement>('#city')!
const welcome = new Welcome()
document.body.append(welcome.content)
document.body.classList.toggle('touch', matchMedia('(pointer: coarse)').matches)

start().catch((error) => {
  console.error(error)
  welcome.fail()
})

async function start() {
  const game = await createGame(canvas, (fraction) => welcome.showProgress(fraction))
  if (import.meta.env.DEV) Object.assign(window, { game })
  game.run()
  await game.surroundingsLoaded((fraction) => welcome.showProgress(0.4 + fraction * 0.6))
  await welcome.ready()
  game.play(new Soundscape(soundPreference.get()))
}
