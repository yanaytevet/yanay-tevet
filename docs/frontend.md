# Frontend conventions

How the Angular code in `yanay-tevet-web/src/app/` is written. Anything visual — palette, type, spacing,
radii, shadows — is `DESIGN.md`. CLAUDE.md's Hard Rules — `@ng-icons` only, no getters or
value-computing methods in templates, generated API clients only, a new app linked from home and the nav
drawer — hold throughout and are not repeated here.

## Components

- Standalone, with `templateUrl` — no inline `template`.
- Dependencies are fields: `readonly dialogService = inject(DialogService)`. No constructor injection in
  a component, directive or service; a component's constructor, when it has one, takes no arguments and
  only sets up effects or subscriptions. Plain classes made with `new` (`PaginatedTableHandler`, the
  debouncers in `common/data/`) take constructor arguments as usual.
- Signal inputs and outputs — `input<T>()`, `input.required<T>()`, `output<T>()` — never `@Input` or
  `@Output`.
- Built-in control flow — `@if`/`@else`, `@for (…; track …)`, `@empty` — never `*ngIf`/`*ngFor`, and
  every `if` and `for` in TypeScript takes braces.
- Comments explain why, not what, and there are no `TODO` comments.

## Styling

`DESIGN.md` is the spec; this is how it is wired. Tailwind utilities, plus the shared classes in
`src/assets/styles/` — `btn` with `btn-primary` / `btn-secondary` / `btn-ghost` / `btn-danger` / `btn-sm`,
`icon-btn` (+ `icon-btn-danger`) in `buttons.css`; `main-input`, `input-label` in `forms.css`; `card`,
`card-interactive`, `chip` + variants, `app-chip`, `page-narrow`, `page-wide` in `surfaces.css`; the dialog
shell in `common/dialogs/dialogs-style.css`. They sit in `@layer components`, so a utility on the same
element overrides them. A component `.css` file is only for what utilities cannot express.

Colour and size come only from the tokens in `src/styles.css` (`@theme`, redefined under `.dark`):
`bg-layer-1…4`, `text-writing` / `-minor` / `-least`, `border-line` / `-subtle`, `bg-accent`,
`text-on-accent`, `danger` / `warning` / `success` / `info` (+ `-soft`), and the text roles `text-label` …
`text-hero` — never a hex value, a stock Tailwind colour or `text-[13px]`, because only the tokens follow the
theme. `DarkModeService` toggles `.dark` on `<html>` from the switch in the left drawer and remembers it in
`localStorage`.

The accent follows the app: `AppAccentService` (`shared/apps/`) writes the current app's key to
`<html data-app>` on navigation, from the registry in `shared/apps/hub-apps.ts` (key, name, icon, first URL
segment). A new app adds an entry there and its colour pair in `styles.css`. Pages are built from the shared
pieces in `common/components/page/` — `app-page-header`, `app-empty-state`, `app-loading-state`,
`app-error-state`, `app-sub-nav` — plus `app-tabs-group` (`common/components/tabs/`) for in-page tabs and
`app-checkbox-mark` (`common/components/inputs/`) for every checkbox; task management is the reference.

`can-hover:` is a custom variant for devices with a mouse; use it for hover-only reveals (row actions), so
touch screens keep them visible.

## Templates

- No `<form (ngSubmit)>`: submit from `<button type="button" (click)="onSubmit()">`.
- No `<label>`: a field's caption is `<span class="input-label">`.
- No semantic elements (`section`, `article`, …), and no more `div` nesting than the layout needs.
- No browser dialogs (`alert`, `confirm`, `prompt`) — `DialogService`.
- No success notification after a backend call. Show errors, or a follow-up the user has to act on.

## Pages and navigation

A page is a lazy route in `app.routes.ts` (`loadComponent`) plus two methods in
`shared/services/routing.service.ts`: `getXxxUrl(): UrlTree` and `navigateToXxx(): Promise<boolean>`.
A template binds `[routerLink]` to a `UrlTree` held in a field or signal, not to a call of the URL
builder — `home.component.html` still calls them directly and is not the model to copy.

API calls are the generated functions, imported from `src/generated-files/<router path>`
(`generated-files/api/task-management`); `create-api` is CLAUDE.md's *API Client Generation Workflow*.

## Dialogs

`DialogService` (`common/dialogs/dialogs.service.ts`) has a method per kind of answer; use the most
specific one — a number comes from `getNumberFromInputDialog`, not from parsing text.

| To get | Method | Resolves to |
|---|---|---|
| nothing — tell the user something | `showNotificationDialog` | `void` |
| yes or no | `getBooleanFromConfirmationDialog` | `boolean` |
| yes, by typing a given phrase | `getBooleanFromTextConfirmationDialog` | `boolean` |
| a number | `getNumberFromInputDialog` | `number \| null` |
| text | `getTextFromInputDialog` | `string \| null` |
| one / several options | `getValueFromSelectionDialog` / `getValuesFromMultipleSelectionDialog` | the value(s), or `null` |
| a range | `getRangeFromRangeDialog` | `RangeDialogOutput \| null` |

`null` means the user cancelled. Each method also takes an optional width in percent (50 by default;
95% on narrow screens).

A dialog of your own extends `BaseDialogComponent<TInput, TOutput>` — its input arrives as `data`, and
`emitClose(result)` answers — and opens with `dialogService.open(Component, data)`. Pass it the ids it
needs, not callbacks: the dialog injects the services it uses and calls the API itself. The one exception
is `ShareDialogComponent` (`common/dialogs/share-dialog/`), the sharing dialog every shared resource
reuses, which takes `listMembers` / `share` / `unshare` from its caller because it serves many APIs;
use it rather than writing another.

## Layout and icons

The main content area is a size container (`@container` in `layout/layout.component.html`), so the
container variants — `@md:`, `@lg:` — follow the content's width rather than the window's and are not
thrown off by the drawer. Prefer them to the viewport ones (`md:`).

Icons come from `@ng-icons` (bootstrap, feather, heroicons, ionicons): import the icon from its set,
expose it as a field, and render it with `[svg]` — no `provideIcons` needed:

```typescript
import {bootstrapGearFill} from '@ng-icons/bootstrap-icons';
import {NgIcon} from '@ng-icons/core';

@Component({imports: [NgIcon], ...})
export class MyComponent {
  protected readonly bootstrapGearFill = bootstrapGearFill;
}
```

```html
<ng-icon [svg]="bootstrapGearFill" class="text-base text-writing-minor" />
```

Size comes from the text size: `text-sm` ≈ 14px, `text-base` ≈ 16px, `text-xl` ≈ 20px.

## Language

The site has nine languages: `en`, `he`, `ar`, `de`, `es`, `fr`, `ru`, `ja`, `zh-Hans` (the backend's
`users.enums.language.Language`; the list, native names and directions are in `shared/i18n/languages.ts`).
`LanguageService.language()` is the account's choice, else the last choice in this browser, else the best
match among the browser's languages, else English. It sets `<html lang>` and `<html dir>`, so `he` and `ar`
flip the whole app; components never set `dir` themselves. The switch is `<app-language-picker>` (drawer,
account settings) or `LanguageChooserService.choose()` for a button or menu entry.

**Every user-facing string is translated, in all nine languages, in the same change that adds it** —
templates, dialog titles, menu entries, errors shown to the user, `aria-label`s and placeholders alike.
Exceptions: admin-only pages (user management, Japanese ingest and review queue) stay English, and text that
comes from users or the backend is shown as is.

### Strings files

Each area keeps its strings in an `i18n/` folder next to its components:

```
workout-plan/i18n/
  en.ts       export const en = {...}; export type WorkoutStrings = typeof en;   ← the contract
  he.ts       export const he: WorkoutStrings = {...};
  ar.ts de.ts es.ts fr.ts ru.ts ja.ts zh-hans.ts (export const zhHans)
  index.ts    export const WORKOUT_STRINGS: Translations<WorkoutStrings> = {en, he, ..., 'zh-Hans': zhHans};
```

The other languages are typed against `en`, so a missing, extra or misspelt key fails the build: **the compiler
is the missing-translation check**. A component reads them with `protected readonly t =
injectStrings(WORKOUT_STRINGS);` and the template with `{{ t().saveChanges }}`. The chrome (top bar, drawer,
footer, home, account settings, app names) is `shared/i18n/chrome/`.

- **Placeholders**: `'{count} days left'` with `fill(t().daysLeft, {count})` (`shared/i18n/strings.ts`).
  Never build a sentence by concatenating fragments; word order differs between languages.
- **Counts**: a `PluralForms` value (`{one: '{count} day', other: '{count} days'}`) and
  `plural(language, count, forms)`. Russian needs `one`/`few`/`many`, Arabic `zero`/`one`/`two`/`few`/`many`.
- **Enum labels**: a `Record<EnumType, string>` inside the strings, so a new enum value fails the build too.
- **Dates and numbers**: `Intl.DateTimeFormat(language, ...)` / `toLocaleString(language)` with
  `LanguageService.language()`; never a hard-coded `'en-US'` or the `date` pipe without a locale.
- Strings are computed per call, not cached, so a language switch re-renders everything without a reload.
- Translations are written by Claude in the same change; there is no external review. Write them as a native
  app would (short, idiomatic), keep product names (Claude, PDF, MCP) as they are.

### Direction

Layout uses logical utilities only: `ms-`/`me-`, `ps-`/`pe-`, `start-`/`end-`, `text-start`/`text-end`,
`border-s`/`border-e`, `rounded-s`/`rounded-e`, and in CSS `margin-inline-start`, `inset-inline-end` and so
on. Never `ml-`/`mr-`/`pl-`/`pr-`/`left-`/`right-`/`text-left`/`text-right` or `margin-left` and friends,
except for something that is physically fixed (a PDF page, a chart axis). Icons that point a direction (back,
forward, chevrons, arrows) get `rtl:-scale-x-100`. User-entered text shown in a layout is wrapped in `<bdi>`;
inputs that take free text get `dir="auto"`.

### How this was built, and what went wrong

Written for the next app that adds languages (Open Lineups reuses this approach).

- **Mechanism**: no library. Typed TS tables per area beat a JSON-based library here: the compiler is the
  missing-key check for free, and strings stay greppable next to their components. The cost is that every
  language ships in each area's chunk (all nine, eagerly); fine at this size, revisit with dynamic `import()`
  per language if chunks grow.
- **Generating translations**: one agent per area, each given the same brief (find every string, write `en.ts`,
  translate, convert physical classes, flip directional icons, then `tsc`/`ngc`/eslint and a grep for leftover
  English text nodes). Areas were disjoint folders so agents never touched the same file.
- **Direction**: `<html dir>` from `LanguageService`. The CDK reads the document direction once at startup and
  its overlay host defaults to `dir="ltr"`; that is why every dialog used to carry its own `dir`. Fix:
  update the root `Directionality` on language change and pass it as the overlay's `direction`.
- **Transforms don't flip**: logical properties cover margins and insets, not `translate-x`. A drawer hidden
  with `-translate-x-full` slides *into* view in RTL; it needs `rtl:translate-x-full` in its closed state.
  `check:rtl` doesn't catch this — look at every slide-in panel in an RTL language.
- **Icons**: `rtl:-scale-x-100` on arrows/chevrons. A chevron that is also rotated (expand/collapse) is flipped
  on a wrapper, or the rotation points the wrong way.
- **Hard parts that needed real code**: sentences built from fragments (rewritten as full templates with
  placeholders, `fill`), counts (`plural` with `Intl.PluralRules`; Russian and Arabic need several forms),
  Hebrew-calendar month names in languages CLDR doesn't name them in (Japanese, Chinese), errors raised in the
  PDF worker (now carry a code, translated on the page), and stored values that were English labels (the
  genre trainer's saved focus moved to ids, with a mapping for old values).
- **Long strings**: German and Russian fit the drawer and buttons at the current widths; Hebrew short
  weekday names needed `min-w-9 px-2` instead of a fixed `w-9`. CJK rendered fine with the system font stack
  once `<html lang>` is set (it picks Japanese vs Chinese glyphs).
- **What's not translated**: text from the backend (error messages, genre profiles, Special Dates' Hebrew
  error messages) and user content.

## New-version refresh

`VersionCheckService` spots a new deploy by comparing the hashed `main-*.js` / `styles-*.css` names this
tab booted from with those in a freshly fetched `/` (not `/index.html`, which Cloudflare redirects). It checks on navigation, when the tab
becomes visible again, when the page comes back from the back-forward cache (`pageshow` with `persisted`,
which iPhone Safari fires without a `visibilitychange`), when the device comes back `online`, and every 5
minutes while the tab is visible; a hidden tab doesn't poll. Checks are at least 30 s apart. It is off under
`ng serve` because those names have no hash, so test it on a production build served locally.
`VersionUpdateBannerComponent` offers a refresh and never forces one; below `sm` it is a full-width bar with
44 px touch targets. `ChunkLoadErrorHandler` reloads automatically when a lazy chunk 404s, at most once a
minute. No build step or `version.json` is involved.

## Live updates (websocket)

`UserWebsocketsService` keeps one socket per tab to `/ws/socket/` and hands pages
`websocketGroupSubscribe(eventType, additionalInfo, callback)`. A dropped socket reconnects with backoff from
1 s to 30 s, at once when the device comes back `online` or the tab becomes visible, and replays every active
subscription; only `disconnect()` keeps it down. A 30 s client ping keeps idle proxies from closing it. A
subscribe frame carries the access token, so the service asks `AuthenticationService.freshAccessToken()` for
one, which renews it first when it is within a minute of expiring. The server ignores a refused subscription
without answering, so a page waiting on one sees nothing rather than an error.

The tasks project page subscribes to `task_project` and reloads through the API on each event, which carries no
data. The server sends it from `TaskManager` and `TaskProjectManager`, so any new way of changing a task or
project has to go through them, or open pages won't notice. A failed announcement never fails the save.
