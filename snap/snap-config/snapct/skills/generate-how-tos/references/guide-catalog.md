# Guide catalog

Candidate guide topics per track. **This is a menu, not a checklist.** Pick only the ones
the research actually supports.

## The selection test

A topic earns a spot only if all three are true:

1. A developer will plausibly need to do it in this repo.
2. Research found a real pattern **and a real example file** to point at.
3. There is something to get wrong — an order, a second file to touch, or a trap.

If a task is "create a file and export a function", it does not need a guide.

Ten true guides beat thirty padded ones. When in doubt, cut.

---

## Backend

| Guide | Include when | Source area |
|---|---|---|
| Add a new environment variable | Config is validated by a schema, or `.env.example` must stay in sync | A2 |
| Add a feature flag | A flag system exists | A2 |
| Add a new model / table | An ORM or schema file exists | A3 |
| Write and apply a migration | A migration tool exists | A3 |
| Add a new endpoint | Routes need registration beyond just a file | A5 |
| Validate a request body | A validation library is wired in | A5 |
| Return a paginated list | A shared pagination convention exists | A5 |
| Add a new feature module end to end | There's a layered or modular convention to follow | A1, A5 |
| Add a role | Roles are defined in a central list | A4 |
| Add a permission and gate an endpoint | Permissions are separate from roles | A4 |
| Make a route public | There's an auth-by-default setup with an escape hatch | A4 |
| Add a background job | A queue or scheduler exists | A6 |
| Enqueue work from a request | Jobs are triggered from request code | A6 |
| Add a third-party integration | An adapter/client layer exists | A7 |
| Receive a webhook | Webhook receivers exist with signature verification | A7 |
| Send a new email or notification | A notification service and templates exist | A8 |
| Add a tenant-scoped model | The app is multi-tenant | A9 |
| Upload a file | Object storage is wired in | A10 |
| Make a model searchable | A search engine is wired in | A11 |
| Add a status to a workflow | An explicit state machine exists | A12 |
| Add an audit event | Audit logging exists | A13 |
| Add a health-check dependency | Health checks check real dependencies | A13 |
| Write a unit test | Always | A14 |
| Write an integration or e2e test | An e2e suite exists | A14 |
| Run the project locally | Always | A15 |
| Ship a change safely | Migrations, deploy order, or rollback are non-trivial | A15 |

## Frontend

| Guide | Include when | Source area |
|---|---|---|
| Add a new page or route | Always | A2 |
| Add a protected route | Auth gating exists | A2 |
| Call a new API endpoint | Always | A3 |
| Mutate data and refresh the UI | A server-state library with cache invalidation is used | A3 |
| Handle an API error | There's a shared error-parsing convention | A3, A12 |
| Add a list page with search, sort, and paging | A shared hook or repeated pattern exists | A3, A8 |
| Add global state | A store library is used | A4 |
| Add a new component | There's a real convention: location, tokens, exports, stories | A5 |
| Use component X correctly | A shared component has a non-obvious API | A5 |
| Build a form with validation | A form library is used | A6 |
| Add an environment variable | Env vars need a type declaration or config entry | A7 |
| Add a server-rendered page | SSR/SSG is in play | A7 |
| Lazy-load a heavy component | Lazy loading is an established pattern | A8 |
| Add a large list without jank | Virtualization is used | A8 |
| Add a new micro-frontend | Micro-frontends exist | A9 |
| Persist something client-side | A storage wrapper or key convention exists | A10 |
| Add a translated string | i18n exists | A11 |
| Add a locale | i18n supports more than one locale | A11 |
| Show an error to the user | A toast or error-boundary convention exists | A12 |
| Track an analytics event | An analytics wrapper exists | A13 |
| Write a component test | Always | A14 |
| Mock an API call in a test | MSW or a mocking layer exists | A14 |
| Write an e2e test | An e2e suite exists | A14 |
| Run the project locally | Always | A15 |

## Mobile

| Guide | Include when | Source area |
|---|---|---|
| Add a new screen | Always | A2, A6 |
| Add a deep link | Deep linking is set up | A2 |
| Pass data between screens | Typed navigation args are used | A2 |
| Add a local entity or table | A local database exists | A3 |
| Write a local database migration | A local database exists — always include this one | A3 |
| Call a new API endpoint | Always | A4 |
| Store something securely | Keychain/Keystore usage exists | A4 |
| Add a native module | Bridging exists | A5 |
| Add a component to the design system | A design system exists | A6 |
| Support dark mode in a new screen | Dark mode is supported | A6 |
| Add a config value per environment | Flavors/schemes exist | A7 |
| Add a native dependency | CocoaPods/SPM/Gradle are in use | A7 |
| Ship an OTA update | An OTA system exists — always include the OTA vs. store boundary | A8 |
| Add a permission | Runtime permissions are used | A9 |
| Add a push notification type | Push is implemented | A10 |
| Route a notification tap to a screen | Push is implemented | A10, A2 |
| Add a background task | Background work exists | A11 |
| Make a screen work offline | Offline support exists | A11 |
| Report a handled error | A crash SDK is wired in | A12 |
| Add a translated string | Localization exists | A16 |
| Write a unit test | Always | A14 |
| Run the app locally on a device | Always | A15 |
| Ship a release | Always | A15 |

## Cross-cutting (combined repos and workspaces)

Write these only when the work genuinely spans units. Put them in their own file.

| Guide | Include when |
|---|---|
| Add a feature end to end (API + UI) | A combined repo where one feature touches both |
| Add a field to an existing entity, end to end | Types or schemas are shared between units |
| Keep types in sync between backend and frontend | There's codegen or a shared types package |
| Add a role and reflect it in the UI | Auth spans units |
| Add a shared package | A workspace with shared packages |
| Run the whole stack locally | More than one unit must run together |

---

## Ordering inside a file

Put the most common task first. Order the rest so that a guide that references another
comes after it. A reader following the file top to bottom should never hit a forward
reference.
