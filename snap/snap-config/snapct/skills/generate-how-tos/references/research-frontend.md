# Research brief — frontend

You are gathering facts so someone else can write step-by-step guides. Work through the
areas below **in order**. Area 1 is mandatory; it tells you which later areas apply.

## How to answer each area

For each area write this block into your findings file:

```markdown
### A3 — Data fetching & API layer
Present: yes
Pattern: a `useGet` hook wrapping TanStack Query; all calls go through `lib/api/client.ts`.
Key files:
- src/lib/api/client.ts:14 — fetch wrapper, attaches auth header
- src/lib/hooks/use-get.ts:9 — the hook every feature uses
Best example: src/routes/_protected/admin/index.tsx:28
To add one: add the path to lib/constants.ts API_ROUTES, then call useGet<Res, Req>(path)
Commands: none
Traps: calling fetch directly skips the 401 handler and the user never gets logged out
```

If the area doesn't exist: `### A3 — ...` / `Present: no` and nothing else.

Rules:
- Read the code. Never answer from how the framework normally works.
- "To add one" is the payload. Trace what a recent real feature touched.
- "Best example" must be the cleanest current instance, not the oldest.
- Copy command names verbatim from `package.json`.

---

## A1 — Orientation (always do this)

- Framework and version. Meta-framework (Next, Nuxt, Remix, TanStack Start, SvelteKit)?
- Rendering model: pure client-side, SSR, SSG, or a mix. If mixed, what decides per route.
- TypeScript or JavaScript. Is `strict` on? Grep the real density of `any` and `@ts-ignore`.
- Entry point and bootstrap order: env load → providers → auth check → router mount.
  Name the file and the real order.
- Folder convention: feature-based, type-based (`components/`, `hooks/`), or atomic design.
  Where does a new feature's code go?
- Path aliases (`@/`, `~/`) and any enforced import boundaries.
- Any scaffolding generator.
- Shared internal packages this app depends on (a design system, a types package).

**Decides:** almost every later area. Be exact about where new code goes.

## A2 — Routing & navigation

- Router library and version. File-based or config-based routing.
- **How a new route is added.** File location, naming, and any registration step.
- Layouts / nested routes: how a route joins an existing shell.
- Code splitting: is each route lazy-loaded, and is that automatic or manual?
- Route guards: where auth gating actually happens — a layout, a loader, a wrapper
  component, or per-page checks. Name the file.
- Where route paths are defined. Is there a `ROUTES` constant, or are strings inline?
- 404 handling and redirects.

**Feeds:** "Add a page", "Add a protected route", "Link between pages".

## A3 — Data fetching & API layer

- HTTP client: a fetch wrapper, Axios, a generated client, or ad-hoc `fetch` per call.
- Is there one API module everything goes through? Name it.
- Server-state library: TanStack Query, SWR, Apollo, RTK Query — or raw effects.
- The **exact hook or function** a new feature should call, with its signature.
- Where endpoint paths/URLs are declared.
- Query key convention, if there is one.
- Cache invalidation after a mutation — the established pattern.
- Where the auth token lives (httpOnly cookie, `localStorage`, memory) and what attaches
  it to requests.
- Token refresh and the global 401/403 handler.
- How API errors are parsed into something the UI renders.
- Loading and empty states: is there a shared component or per-page markup?

**Feeds:** "Call a new endpoint", "Mutate data and refresh the list", "Handle an API error".

## A4 — State management

- Client/UI state: Context, Redux, Zustand, Jotai, Pinia, NgRx, or component state.
- Whether more than one coexists, and which one new code should use.
- Where a new store/slice goes and how it's registered.
- Whether server data is deliberately kept out of the client store.
- Persisted state (`redux-persist`, manual `localStorage`) and its rehydration rules.

**Feeds:** "Add global state", "Share state between components".

## A5 — Design system & styling

- Component library: internal design system, third-party (MUI, Chakra, Radix/shadcn,
  Ant), or bespoke.
- Styling approach: Tailwind, CSS Modules, CSS-in-JS, SASS/BEM. Is it consistent?
- Design tokens: where colors, spacing, and typography are defined.
- Theming and dark mode: how a component picks up the theme.
- **How a new component is created**: file location, naming, export convention, whether
  it must be added to a barrel file or the design-system package.
- Storybook or equivalent, and whether a new component is expected to get a story.
- Responsive breakpoints: defined centrally or ad hoc.
- Components with a non-obvious correct usage (a Select that needs a specific prop shape,
  a Dialog that needs a portal root). These make excellent guides.

**Feeds:** "Add a component", "Style a component", "Use the design system correctly".

## A6 — Forms & validation

- Form library: React Hook Form, Formik, VeeValidate, Angular forms, or manual wiring.
- Validation library and where schemas live.
- Whether validation schemas are shared with the backend.
- The established shape of a form: field components, error display, submit handling.
- Server-side validation errors: how they get mapped back onto fields.

**Feeds:** "Build a form", "Show validation errors".

## A7 — Build, env config & rendering

- Bundler and config file.
- Env vars: build-time (`VITE_`, `NEXT_PUBLIC_`, `REACT_APP_`) or runtime-fetched config.
  **How a new one is added**, including any type declaration file.
- What is safe to expose to the client, and where that boundary is enforced.
- Code splitting and chunking config.
- Bundle size budgets in CI, if any.
- Source maps in production and where they're uploaded.
- For SSR/SSG: what runs on the server, how data is passed to the client, and the
  hydration rules a new page must follow.

**Feeds:** "Add an environment variable", "Add a server-rendered page".

## A8 — Performance patterns

- Lazy loading: routes, heavy components, images. The established pattern for each.
- Long lists: is virtualization used, and with which library?
- Memoization: deliberate or scattered.
- Image handling: `srcset`, modern formats, an image CDN or optimization component.

**Feeds:** "Add a large list", "Lazy-load a heavy component".

## A9 — Micro-frontends

*Skip unless there is more than one deployable frontend sharing a shell.*

- Composition: build-time packages, Module Federation, single-spa, iframes.
- How a new remote/app is registered with the host.
- Shared dependency versioning rules.
- Cross-app communication.
- Failure isolation — what happens when one remote fails to load.

**Feeds:** "Add a new micro-frontend", "Share code between apps".

## A10 — Client storage & offline

- Inventory every `localStorage` / `sessionStorage` / IndexedDB / cookie key in use.
  Grep `setItem(` and list the key names.
- The established wrapper, if there is one, and the key naming convention.
- Service worker: what's cached and how it's invalidated.
- Offline detection and degradation.

**Feeds:** "Persist something client-side".

## A11 — Internationalization

*Skip if the app is single-language with no i18n library.*

- Library and config. Where translation files live.
- **How a new string is added**: key naming convention, which files must be updated.
- How a locale is added.
- Pluralization and RTL handling.
- Locale-aware number, date, and currency formatting — the shared helper.

**Feeds:** "Add a translated string", "Add a locale".

## A12 — Errors & monitoring

- Error boundaries: where they sit and whether a new feature needs its own.
- The global API error handler.
- Error tracking SDK, where it's initialized, and how to report a handled error.
- Network-failure UX: retry banners, toasts, optimistic-update rollback.
- Toast/notification system and how to trigger one.

**Feeds:** "Show an error to the user", "Report an error to monitoring".

## A13 — Security & third-party scripts

- Any `dangerouslySetInnerHTML` / `v-html` / `[innerHTML]` and the sanitizer used.
- CSP, and whether a new inline script or external host needs a config change.
- Cookie flags and CSRF handling if auth is cookie-based.
- Third-party scripts embedded, and the loading strategy for each.
- Analytics: the tracking wrapper, event naming convention, and consent gating.
- What must never go into an event payload.

**Feeds:** "Track an analytics event", "Embed a third-party widget".

## A14 — Testing

- Unit/component framework and config file.
- File naming and location convention.
- API mocking: MSW, fixtures, or intercepts. Where handlers live and how to add one.
- E2E framework, where specs live, and how to run one.
- Test utilities: a custom `render` with providers, factory helpers.
- Visual regression and accessibility checks, if any.
- The exact commands: run all, run one file, run in watch mode.

**Feeds:** "Write a component test", "Write an e2e test", "Mock an API call in a test".

## A15 — Local dev, CI & shipping

- Getting it running from a clean clone: exact command sequence.
- Whether it needs a real backend, a proxy, or mocks.
- Env file setup.
- Dev server command and port.
- CI steps that block a merge.
- Pre-commit hooks.
- Hosting/deploy target and preview deployments.
- Cache busting and how a user on a stale bundle is handled.
- Rollback procedure.

**Feeds:** "Run it locally", "Ship a change safely".

## A16 — Conventions & code quality

- ESLint / Prettier / Stylelint configs, and which are CI-blocking.
- TS strictness reality: count `any`, `@ts-ignore`, `@ts-nocheck`.
- Component naming and file naming conventions.
- Feature flags: system, how a flag is read in a component.
- Multi-tenant theming or white-labeling, if present.
- Legacy code: any older stack still loaded (jQuery, an old Angular app), and which parts
  of the app are actively built on versus avoided.

**Feeds:** every guide's "Watch out for" bullets, and "Getting started".

---

## Also run

The frontend section of `grep-signals.md`. Report only hits that change what a guide
should tell someone to do.
