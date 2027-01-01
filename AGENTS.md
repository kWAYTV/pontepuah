# Working on Pontepuah

- Read `docs/architecture.md` first, and the spec in `openspec/specs/` of whatever you change.
- When behavior changes, change its spec too. Bigger changes start with `/openspec-propose`.
- Name folders after things in the game. No utils, common, helpers, services or managers.
- One idea per file. Delete code that is no longer used.
- `city-data` and `src` share only `city-format`.
- Every text exists in `src/language/gl.ts` and `src/language/es.ts`.
- Never store or publish the Cadastre's facade photos.
- Before finishing: `pnpm typecheck && pnpm test && pnpm build`, and look at the change in a browser at computer and phone sizes.
