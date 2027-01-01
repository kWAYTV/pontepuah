import type { Trade } from '../../city-format/city.ts'

interface TradeLook {
  /** Which painted interior it shows. */
  interior: string
  /** Sign background and letters for shops whose real sign nobody has described. */
  signs: [background: string, letters: string][]
  awning?: number
  /** Shut by day, and lit in color at night. */
  isClub?: true
}

const DARK: [string, string] = ['#1d1f21', '#f4f1ea']
const LIGHT: [string, string] = ['#efece4', '#23272b']
const WOOD: [string, string] = ['#4a2f1f', '#f0dfba']

/** `awning` is the share of these shops that have one. */
export const TRADE_LOOKS: Record<Trade, TradeLook> = {
  bank: { interior: 'office', signs: [['#0b4f8a', '#ffffff'], ['#a31621', '#ffffff'], ['#ffffff', '#0b4f8a']] },
  bar: { interior: 'wine', signs: [WOOD, DARK, ['#6b1b1b', '#f7e7c6'], ['#1f3d2e', '#f0e6cf']], awning: 0.5 },
  beauty: { interior: 'barber', signs: [DARK, LIGHT, ['#d9a7b0', '#2b1c20'], ['#ffffff', '#1d1f21']] },
  books: { interior: 'books', signs: [['#1f4d3a', '#f4efdc'], LIGHT, ['#8c2f1b', '#fbf2df']] },
  cafe: { interior: 'cafe', signs: [WOOD, ['#2f4a43', '#f2ead6'], DARK, ['#c9a26b', '#2a1c10']], awning: 0.6 },
  club: { interior: 'wine', signs: [['#0c0c10', '#ff4f9a'], ['#0c0c10', '#6fd6ff'], ['#120a1c', '#e9d5ff'], ['#0c0c10', '#ffffff']], isClub: true },
  electronics: { interior: 'optician', signs: [['#103a7a', '#ffffff'], ['#d4371c', '#ffffff'], DARK] },
  fashion: { interior: 'clothing', signs: [DARK, ['#ffffff', '#111111'], LIGHT, ['#2b2b33', '#e9dcc0']], awning: 0.12 },
  flowers: { interior: 'flowers', signs: [['#2f5a3c', '#ffffff'], LIGHT, ['#7a3558', '#fff0f5']], awning: 0.5 },
  food: { interior: 'deli', signs: [['#b3202a', '#ffffff'], ['#1e6d3c', '#ffffff'], ['#f1c232', '#1c1a14'], LIGHT], awning: 0.35 },
  home: { interior: 'hardware', signs: [['#c05a1c', '#ffffff'], ['#274e6d', '#ffffff'], LIGHT] },
  hotel: { interior: 'office', signs: [DARK, ['#6d5a34', '#fff5dc'], LIGHT], awning: 0.3 },
  laundry: { interior: 'laundromat', signs: [['#1b6aa8', '#ffffff'], ['#ffffff', '#1b6aa8']] },
  office: { interior: 'office', signs: [LIGHT, ['#17456b', '#ffffff'], ['#3c4a3f', '#ffffff']] },
  optician: { interior: 'optician', signs: [['#ffffff', '#1f4e79'], DARK] },
  other: { interior: 'hardware', signs: [LIGHT, DARK, ['#3f5a63', '#ffffff']], awning: 0.15 },
  pharmacy: { interior: 'pharmacy', signs: [['#ffffff', '#138a4e'], ['#138a4e', '#ffffff']] },
  restaurant: { interior: 'restaurant', signs: [WOOD, DARK, ['#5a1e1a', '#f6e7c8'], ['#22403f', '#f3ead6']], awning: 0.45 },
  sport: { interior: 'sport', signs: [['#101820', '#ffd100'], ['#c8102e', '#ffffff'], LIGHT] },
}
