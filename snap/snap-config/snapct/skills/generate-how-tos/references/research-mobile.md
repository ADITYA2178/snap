# Research brief — mobile

You are gathering facts so someone else can write step-by-step guides. Work through the
areas below **in order**. Area 1 is mandatory; it decides which later areas apply and
which platform tags matter.

Tags: `[Android]` `[iOS]` `[RN]` (React Native) `[Flutter]` `[KMP]`. Ignore tags that
don't match what Area 1 found.

## How to answer each area

For each area write this block into your findings file:

```markdown
### A2 — Navigation & deep links
Present: yes
Pattern: React Navigation, native stack, routes typed in a single param list.
Key files:
- src/navigation/RootNavigator.tsx:18 — stack definition
- src/navigation/types.ts:5 — RootStackParamList
Best example: src/navigation/RootNavigator.tsx:34 — the Settings screen registration
To add one: add the route to RootStackParamList, then register a Screen in RootNavigator
Commands: none
Traps: a screen missing from the param list still compiles but breaks typed navigate()
```

If the area doesn't exist: `### A2 — ...` / `Present: no` and nothing else.

Rules:
- Read the code and the platform config files. Never answer from general knowledge.
- "To add one" is the payload. Trace what a recent real feature touched.
- Copy command and lane names verbatim from `package.json`, `Fastfile`, gradle tasks.

---

## A1 — Orientation (always do this)

- Repo model: separate native repos, one cross-platform repo, or a shared-logic layer
  feeding native UIs.
- `[Android]` Kotlin or Java, and the real ratio. Compose or Views. Module structure.
- `[iOS]` Swift or Objective-C, and the real ratio. SwiftUI or UIKit. Xcode project vs
  workspace vs SPM packages.
- `[RN]` Expo or bare. New Architecture on or off. React Native version.
- `[Flutter]` Flutter/Dart version. State management actually used in practice.
- `[KMP]` What lives in `commonMain`, and what stays platform-specific.
- Any legacy hybrid layer (Cordova, Ionic/Capacitor) still present.
- App targets: consumer app, partner app, internal app. How they share code.
- Dependency injection: Hilt/Dagger, Koin, Swinject, manual, or a JS-side container.
- Folder convention. Where does a new feature's code go?

**Decides:** every later area. Be exact about where new code goes.

## A2 — Navigation & deep links

- Navigation library and version.
- **How a new screen is registered.** Every file that must change: route enum, param
  list, navigator, graph XML, storyboard.
- Typed navigation arguments, if used.
- Tabs, stacks, and modals: how a screen joins an existing shell.
- Back button and gesture handling conventions.
- Deep links: scheme vs Universal Links / App Links. Where the mapping from URL to screen
  lives. What must be added for a new deep link, including the platform manifest entries.
- Cold-start deep link handling.

**Feeds:** "Add a screen", "Add a deep link", "Pass data between screens".

## A3 — Local data & persistence

- Local store: Room `[Android]`, Core Data / SwiftData `[iOS]`, SQLite, WatermelonDB,
  Realm, MMKV, Drift, or key-value only.
- Where entities/schemas are defined and how a new one is added.
- Migration mechanism and versioning. **What a schema change requires** — this is a
  crash risk, so be exact.
- Whether local data is a disposable cache or a source of truth.
- What logout must clear.

**Feeds:** "Add a local table/entity", "Write a local migration", "Clear data on logout".

## A4 — API, auth & secure storage

- HTTP client: Retrofit/OkHttp, URLSession/Alamofire, Axios/Dio/fetch, Ktor.
- The single API layer new features call through, if there is one.
- **How a new endpoint call is added**: interface method, generated client, or a service
  module. Give the exact shape.
- Interceptors: auth header, retry, logging. Where they're registered.
- Token storage: Keychain `[iOS]`, Keystore/EncryptedSharedPreferences `[Android]`, a
  wrapper library. Flag anything storing tokens in `UserDefaults` / `SharedPreferences` /
  `AsyncStorage`.
- Token refresh, including the app-backgrounded-for-days case.
- Biometric gating, if present.
- Certificate pinning and where the pins live.
- Base URL per environment.
- Error response parsing into a shared error type.

**Feeds:** "Call a new API endpoint", "Store something securely", "Add an interceptor".

## A5 — Native modules & bridging

*Skip for fully native apps with no bridge.*

- Inventory of custom native modules. For each: what it does, which platforms, where the
  native and JS/Dart sides live.
- **How a new native module is added**: file locations per platform, registration step,
  and the type declaration on the JS/Dart side.
- Threading and data-format rules at the bridge boundary.
- Which third-party native SDKs are wrapped by a custom module.

**Feeds:** "Add a native module", "Call native code from JS/Dart".

## A6 — UI, design system & platform adaptation

- Component library: internal design system, Material/Cupertino defaults, or bespoke.
- Design tokens: where colors, spacing, and typography live. Grep for hardcoded hex values
  to see whether tokens are actually used.
- **How a new screen or component is created**: file location, naming, and any registration.
- Platform adaptation: does the app deliberately differ per OS, and how is that expressed?
- Dark mode support and how a new component picks it up.
- Dynamic Type / font scaling handling.
- Responsive layout across phone, tablet, foldable.
- Preview/catalog tool (SwiftUI Previews, Storybook, Widgetbook) and whether new
  components are expected to have one.

**Feeds:** "Add a screen", "Add a component", "Support dark mode".

## A7 — Build, flavors & signing

- Build variants / flavors / schemes per environment and what actually differs between
  them: bundle ID, API URL, icon, feature flags.
- **How a new environment-specific value is added.**
- Version and build number scheme, and where they're bumped.
- Signing: where certificates, profiles, and keystores live. Match, manual, or CI-managed.
- Build automation: Fastlane lanes, Bitrise, Codemagic, EAS. Copy the lane names.
- Native dependency managers: CocoaPods, SPM, Gradle, npm/pub. Pinning policy.

**Feeds:** "Add a config value per environment", "Build a release", "Add a native dependency".

## A8 — OTA updates & store compliance

*Skip if there's no OTA mechanism and no store metadata in the repo.*

- OTA system: CodePush, EAS Update, Shorebird. What can ship OTA vs. what needs a store
  submission. **This boundary must be explicit in a guide** — it's a common mistake.
- Rollout and rollback commands.
- Forced-update detection for breaking API changes.
- `[iOS]` `PrivacyInfo.xcprivacy` — what a new SDK or API usage requires adding.
- `[iOS]` App Tracking Transparency gating.
- `[Android]` Play Data Safety declarations kept in the repo.
- Target/min SDK versions and where they're set.

**Feeds:** "Ship an OTA update", "Add an SDK without breaking store review".

## A9 — Permissions

- Every permission declared today. `Info.plist` usage keys `[iOS]`,
  `AndroidManifest.xml` `[Android]`, plus any config plugin entries `[RN]`.
- **How a new permission is added**: every file, including the usage-description string
  and any runtime request helper.
- The rationale/priming pattern used before the OS prompt.
- Denied and permanently-denied handling, including the deep link to system settings.

**Feeds:** "Add a permission", "Handle a denied permission".

## A10 — Push notifications

*Skip if push isn't implemented.*

- Provider: APNs, FCM, OneSignal, Airship, Expo Push.
- Device token registration and sync with the backend.
- Handling in all three states: foreground, background, terminated. Name the handler
  for each.
- **How a new notification type is added**, including its payload shape and routing to
  a screen.
- Silent/background push, if used.
- Permission prompt timing.

**Feeds:** "Add a notification type", "Route a notification tap to a screen".

## A11 — Offline & background work

*Skip if the app assumes connectivity and does no background work.*

- Offline support: real, partial, or none.
- Sync strategy and conflict resolution.
- Offline action queue and its replay behaviour.
- Background task APIs: `BGTaskScheduler` `[iOS]`, `WorkManager` `[Android]`, headless JS.
  **How a new background task is registered**, including platform config entries.
- Lifecycle handling: foreground, background, terminated. State restoration.

**Feeds:** "Add a background task", "Make a screen work offline".

## A12 — Crashes, errors & logging

- Crash SDK: Crashlytics, Sentry, Bugsnag. Wired for both platforms?
- Symbol upload: dSYMs `[iOS]`, ProGuard/R8 mapping `[Android]`. Is it in the release
  pipeline, and does a new build need anything?
- How to log a handled/non-fatal error.
- Logging convention, and what must not be logged in release builds.
- `[Android]` ANR tracking.

**Feeds:** "Report an error", "Debug a crash from production".

## A13 — Security hardening

- Secure storage usage (cross-check A4).
- Obfuscation: R8/ProGuard rules `[Android]`. What a new library might need added to
  `proguard-rules.pro`.
- Root/jailbreak detection, attestation (Play Integrity, App Attest).
- WebView usage and JS bridge exposure.
- Screenshot / screen-recording protection on sensitive screens.
- How API keys are injected at build time rather than committed.

**Feeds:** "Add a secret safely", "Protect a sensitive screen".

## A14 — Testing

- Unit test framework per platform and where tests live.
- UI/instrumentation tests: XCUITest, Espresso, Detox, Maestro, `flutter_test`.
- Mocking approach for network and native modules.
- Snapshot testing, if present.
- Device farm usage in CI.
- The exact commands: run unit tests, run UI tests, run one file.

**Feeds:** "Write a unit test", "Write a UI test".

## A15 — Local dev, CI & release

- Getting it building from a clean clone: exact steps, including tool versions,
  `pod install`, gradle sync, `.env` setup.
- Running on a simulator/emulator and on a real device.
- Which features can't be tested in a simulator (push, camera, biometrics, background).
  What the workaround is.
- Mock API setup for local dev.
- CI pipeline and what blocks a merge.
- Beta distribution: TestFlight, Play internal track, Firebase App Distribution.
- Release runbook: version bump, signing, submission, staged rollout, halting a rollout.
- What "rollback" actually means here — halting a rollout and shipping forward.

**Feeds:** "Run it locally", "Ship a release", "Test a push notification".

## A16 — Conventions & localization

- Linters: SwiftLint, ktlint, detekt, ESLint, `flutter analyze`. Which block CI.
- Naming and file organization conventions.
- String localization: `.strings` / `.xcstrings` `[iOS]`, `strings.xml` `[Android]`,
  i18n JSON `[RN]`/`[Flutter]`. **How a new string is added**, and how a new locale is added.
- RTL support, including layout mirroring.
- Locale-aware formatting helpers.
- Legacy code: old architecture screens, mixed languages, partial migrations. Which parts
  are actively built on versus avoided.

**Feeds:** "Add a translated string", every guide's "Watch out for" bullets.

---

## Also run

The mobile section of `grep-signals.md`. Report only hits that change what a guide should
tell someone to do.
