const PATHS = {
  map: 'M9 4 3 6.5v13L9 17l6 3 6-2.5v-13L15 7 9 4Zm0 0v13m6-10v13',
  briefcase: 'M4 8h16v11H4zM9 8V5h6v3M4 13h16',
  car: 'M4 16v-4l2.2-5h11.6L20 12v4M3 16h18v2H3zM6.5 18v1.5M17.5 18v1.5M4 12h16',
  sliders: 'M4 7h9m4 0h3M4 12h3m4 0h9M4 17h11m4 0h1M15 5v4M9 10v4M17 15v4',
  menu: 'M4 7h16M4 12h16M4 17h16',
  close: 'M6 6l12 12M18 6 6 18',
  door: 'M6 20V4h9v16M4 20h16M12 12h.01M15 8l4 2v10',
  up: 'M12 19V6m-6 6 6-6 6 6',
  brake: 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16Zm0 4v5m0 3h.01',
  bag: 'M5 8h14l-1 12H6L5 8Zm4 3V6a3 3 0 0 1 6 0v5',
  flag: 'M6 21V4h12l-3 4 3 4H6',
  bird: 'M5 20c0-9 3-15 9-15 3 0 5 2 5 4l-4 2c0 6-4 9-10 9Zm9-11h.01',
  horn: 'M4 10v4h4l7 4V6L8 10H4Zm14-1a4 4 0 0 1 0 6',
} as const

export type IconName = keyof typeof PATHS

/** The same drawing, for a canvas of 24 units. */
export function iconPath(name: IconName): Path2D {
  return new Path2D(PATHS[name])
}

export function icon(name: IconName): SVGSVGElement {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('viewBox', '0 0 24 24')
  svg.setAttribute('aria-hidden', 'true')
  const path = document.createElementNS('http://www.w3.org/2000/svg', 'path')
  path.setAttribute('d', PATHS[name])
  svg.append(path)
  return svg
}
