# Pontepuah

Pontevedra as a browser game: walk and drive through its real streets, on a computer or a phone.

- 5 × 5 km with 8,507 stretches of street, about 29,600 building parts, 71,600 trees and 2,042 shopfronts with their real names
- Building heights measured by laser, roof colors from the aerial photo, and wall colors from the Cadastre's facade photos
- 50 landmarks and 31 monuments modelled in Blender, from A Peregrina and San Francisco to Ravachol
- El Búho Azul, PTV, The Groove House, Ánimas, Discoteca Tropicana, Sala Zennet, La Cueva, Cherry Club, Pool House, Bar Celos and the shop Culebra Studio, open, with their rooms, lights and music
- Car parks with cars to take, and benches, bus stops and terraces where they are in the city
- People in the street who need a taxi or a delivery, a race over four bridges, and twenty hidden parrots
- Galician and Spanish

## Run it

```sh
pnpm install
pnpm dev
```

## Publish it

The build is a folder of static files (`dist/`, about 60 MB). Players only download the area around them.

### Cloudflare Workers

Requests for static files are free and unlimited, with no charge for traffic.

```sh
pnpm dlx wrangler login
pnpm deploy:cloudflare
```

### Homelab with Cloudflare Tunnel

1. In Cloudflare Zero Trust, create a tunnel and point its public hostname to `http://web:8080`.
2. Put its token in `.env` as `TUNNEL_TOKEN=…`.
3. Start both containers:

```sh
docker compose --profile tunnel up -d --build
```

## Update the city

| Command | What it does |
|---|---|
| `pnpm city` | Builds `public/city/` from the downloads in `.cache/`, and says which Blender models need `pnpm models` again |
| `pnpm inspect` | Walks every street and lists steps, steep stretches, and walls in the way |
| `pnpm inspect:obstacles` | Lists trees, lamps, furniture and parked cars that stand on a roadway |
| `pnpm people` | Packs the people and their movements into `public/people/` |
| `pnpm facades` | Measures wall colors building by building. Takes a while, and continues where it stopped |
| `pnpm murals` | Paints the murals of El Búho Azul, The Groove House, Cherry Club and Culebra Studio, which `pnpm models` puts on their walls |
| `pnpm models` | Exports the Blender models to `public/models/` (needs `blender` in the path) |

Delete a file from `.cache/` to download that source again. Keep `.cache/facade-colors.json`: it is the slow one.

## Work on it

- [How the code is organised](docs/architecture.md)
- [What the game does](openspec/specs) is specified with [OpenSpec](https://github.com/Fission-AI/OpenSpec). Change the spec together with the behavior: `/openspec-propose "your idea"`.
- [Data and licences](NOTICE.md)
