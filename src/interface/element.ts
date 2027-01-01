type Child = Node | string | undefined | false

type Properties<T extends keyof HTMLElementTagNameMap> = Partial<Omit<HTMLElementTagNameMap[T], 'style' | 'attributes'>> & {
  attributes?: Record<string, string>
}

/** Creates an HTML element with its properties and children. */
export function element<T extends keyof HTMLElementTagNameMap>(
  tag: T,
  { attributes = {}, ...properties }: Properties<T> = {},
  ...children: Child[]
): HTMLElementTagNameMap[T] {
  const node = Object.assign(document.createElement(tag), properties)
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value)
  node.append(...children.filter((child) => child !== undefined && child !== false))
  return node
}

/** Changes text only when it is different, because the HUD asks on every frame. */
export function setText(node: HTMLElement, value: string) {
  if (node.textContent !== value) node.textContent = value
}
