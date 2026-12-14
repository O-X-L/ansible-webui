# Frontend Migration: Custom Vite MPA → SvelteKit SPA

> **Status:** PLAN ONLY — nothing has been implemented yet.
>
> **Goal:** Replace the current custom "multi-entry Vite + Django templates" frontend with a
> **SvelteKit SPA** (same approach as
> [O-X-L/openwrt-controller](https://github.com/O-X-L/openwrt-controller) `server/frontend/`), and
> replace the custom **URL-hash** routing (`/ui#jobs&edit=1`) with **real sub-locations and URL
> query parameters** (`/ui/jobs?edit=1`).
>
> **Non-goals (kept as-is):**
> - Component library stays **flowbite-svelte** (no shadcn refactor).
> - Backend API (`/api/*`) and Django models/endpoints stay unchanged.
> - TailwindCSS (postcss plugin) and ECharts stay.
> - No SSR — pure client-rendered SPA (`ssr = false`, `adapter-static` with fallback).

---

## Table of contents

1. [Current architecture](#1-current-architecture-summary)
2. [Target architecture](#2-target-architecture)
3. [URL mapping](#3-url-mapping-hash--sub-location--query-param)
4. [**Phase 0 — E2E test hardening (pre-start)**](#4-phase-0--e2e-test-hardening-pre-start)
5. [Phase 1..n — Migration steps](#5-migration-steps)
6. [Frontend changes (detailed)](#6-frontend-changes-detailed)
7. [Backend changes](#7-backend-changes)
8. [Build pipeline changes](#8-build-pipeline-changes)
9. [Decisions & remaining risks](#9-decisions--remaining-risks)

---

## 1. Current architecture (summary)

- **Frontend** (`frontend/`): Svelte 5 + Tailwind + flowbite-svelte, but **not** SvelteKit.
  It is a **multi-page Vite app** with 5 entry points (`src/main.ts`, `home.ts`, `login.ts`,
  `login_saml.ts`, `system.ts`) that `mount()` individual components into placeholder DOM ids
  (`#nav`, `#footer`, `#home`, `#system`, `#login`, `#login-saml`).
- **Backend** (`src/oxl_ansible_webui/aw/`): Django renders HTML templates
  (`templates/base.html`, `home.html`, `system.html`, `registration/login.html`) referencing
  the built JS bundles under `/static/dist/`.
- **Routing** is server-side by Django views (`aw/views/main.py`) for only two real routes
  (`/ui`, `/ui/system`); all in-page state (active tab, open modals) lives in the **URL hash**,
  parsed manually in `frontend/src/util/main.ts`.
- **Auth:** Django `LoginView` at `/a/login/` (SAML `/a/saml/init/`, fallback
  `/a/login/fallback/`), logout POST to `/o/`. Deep-link preservation is a custom
  `sessionStorage` hash hack (`storeRedirectHash` / `getStoredRedirectHash`).

### Current URL-hash logic (to be removed)

In `frontend/src/util/main.ts`:

| Function | Purpose |
|---|---|
| `getURLHash()` / `getURLHashPage()` | read `window.location.hash` |
| `getURLHashParams()` | parse `#jobs&edit=1` → `{edit: 1}` |
| `setURLHashParams(hash, params)` | write hash (`window.location.hash = ...`) |
| `storeRedirectHash()` / `getStoredRedirectHash()` | persist hash across login (`sessionStorage`) |
| `redirectTo(url)` | hash-preserving redirect helper |

Consumers: `base/Home.svelte`, `base/System.svelte`, `base/home/Jobs.svelte`,
`base/home/Logs.svelte`, `base/home/forms/JobExecution.svelte`, `base/home/util/JobUtils.ts`.

---

## 2. Target architecture

- **Frontend:** SvelteKit in `frontend/`, `@sveltejs/adapter-static` with `fallback: 'index.html'`
  and `ssr = false` (pure client-rendered SPA, same as openwrt-controller). File-based routing
  under `frontend/src/routes/`.
- **Backend:** Django serves the SPA shell (`index.html`) for all `/ui/*` routes; keeps `/api/*`,
  `/a/*` (auth), `/_admin/`, `/static/*` unchanged. **All auth pages stay under `/a/`** and remain
  Django-rendered (see §6.4).
- Routing state uses `$page.url.pathname` + `$page.url.searchParams`, navigated via
  `$app/navigation` `goto()` / `replaceState()` instead of `window.location.hash`.

### Target directory layout (`frontend/src/`)

```
frontend/
├─ package.json            # add @sveltejs/kit + @sveltejs/adapter-static
├─ svelte.config.js        # adapter-static (fallback: 'index.html'), vitePreprocess
├─ vite.config.ts          # sveltekit() plugin
├─ tsconfig.json           # extends ./.svelte-kit/tsconfig.json
├─ tailwind.config.js      # unchanged (content globs already cover src/**)
├─ postcss.config.js       # unchanged
└─ src/
   ├─ app.html             # SPA shell (replaces templates/base.html + Head.svelte)
   ├─ app.css              # tailwind entry (replaces src/tailwind.css)
   ├─ lib/                 # shared code/components (moved from src/base + src/util)
   │  ├─ Share.ts          # the $share writable store
   │  ├─ api.ts            # apiGet/apiEdit/... (unchanged logic)
   │  ├─ translate.ts      # i18n (unchanged)
   │  ├─ main.ts           # only the non-hash helpers (hashString, isSet, ...)
   │  ├─ Config.ts, Types.ts, Style.ts, DarkLightMode.ts, colors.ts, form.ts
   │  ├─ flowbite-custom/  # Modal, MultiInput, MultiSelect
   │  └─ components/       # Nav, Footer, Head(+CSP), + all base/home/*, base/system/*
   └─ routes/
      ├─ +layout.svelte    # shell: Nav + Footer + bootstrap ($share, i18n, theme)
      ├─ +layout.ts        # export const ssr = false
      ├─ +page.svelte      # redirect "/" → "/ui/dashboard" (or login)
      └─ ui/
         ├─ +layout.svelte             # auth-zone tab bar (home section) + guard
         ├─ +page.svelte               # redirect → /ui/dashboard
         ├─ dashboard/+page.svelte     # Dashboard.svelte
         ├─ jobs/+page.svelte          # Jobs.svelte
         ├─ logs/+page.svelte          # Logs.svelte
         ├─ repositories/+page.svelte  # Repositories.svelte
         ├─ credentials/+page.svelte   # Credentials.svelte
         ├─ alerts/+page.svelte        # Alerts.svelte
         └─ system/
            ├─ +layout.svelte          # system-section tab bar
            ├─ +page.svelte            # redirect → /ui/system/settings
            ├─ settings/+page.svelte   # Settings.svelte
            ├─ permissions/+page.svelte# Permissions.svelte
            ├─ admin/+page.svelte      # iframe → /_admin/
            ├─ environment/+page.svelte# Environment.svelte
            ├─ api-keys/+page.svelte   # APIKeys.svelte
            ├─ api-docs/+page.svelte   # iframe → /api/_docs
            └─ hostkeys/+page.svelte   # SSHHostkeys.svelte
```

> The existing leaf components (`Jobs.svelte`, `Logs.svelte`, …, `Settings.svelte`, …) already
> do their own `onMount` data-fetching and are self-contained, so they move over almost
> unchanged. The tab "container" components (`Home.svelte`, `System.svelte`) are replaced by
> `+layout.svelte` files that render the tab bar (links) + `<slot/>`.
>
> The **login pages are intentionally NOT part of the SvelteKit route tree** — they stay
> Django-rendered under `/a/` (see §6.4). The SvelteKit SPA covers only the authenticated
> `/ui/*` area.

---

## 3. URL mapping (hash → sub-location / query param)

### Main navigation

| Current | Target |
|---|---|
| `/ui` | `/ui/dashboard` (keep `/ui` as redirect) |
| `/ui#dashboard` | `/ui/dashboard` |
| `/ui#jobs` | `/ui/jobs` |
| `/ui#logs` | `/ui/logs` |
| `/ui#repositories` | `/ui/repositories` |
| `/ui#credentials` | `/ui/credentials` |
| `/ui#alerts` | `/ui/alerts` |
| `/ui/system` | `/ui/system/settings` (keep `/ui/system` as redirect) |
| `/ui/system#settings` | `/ui/system/settings` |
| `/ui/system#permission` | `/ui/system/permissions` |
| `/ui/system#admin` | `/ui/system/admin` |
| `/ui/system#env` | `/ui/system/environment` |
| `/ui/system#api_keys` | `/ui/system/api-keys` |
| `/ui/system#api_docs` | `/ui/system/api-docs` |
| `/ui/system#hostkey` | `/ui/system/hostkeys` |

### State / modal params

| Current | Target |
|---|---|
| `#jobs&edit=<id>` | `/ui/jobs?edit=<id>` |
| `#jobs&exec=<id>` | `/ui/jobs?exec=<id>` |
| `#logs&job=<id>` | `/ui/logs?job=<id>` |
| `#logs&job=<id>&exec=<id>` | `/ui/logs?job=<id>&exec=<id>` |

> **Search** (`#jobs&search=id:<id>`): **out of scope.** The flowbite `Table` search filter does not
> currently drive the URL, and the existing `setSearchByURL`/search-from-URL code is already
> commented out. Search stays client-side only; wiring it into `?search=` is a possible future
> enhancement, not part of this migration.

### Cross-links (currently hash redirects)

| Current code | Target |
|---|---|
| `JobUtils.redirectLogs(id)` → `/ui#logs&job=<id>` | `goto('/ui/logs?job=<id>')` |
| `Logs.svelte` rerun → `/ui#jobs&exec=<id>` | `goto('/ui/jobs?exec=<id>')` |
| `Logs.svelte` edit → `/ui#jobs&edit=<id>` | `goto('/ui/jobs?edit=<id>')` |

### Email templates (`templates/email/alert.{txt,html}`)

| Current | Target |
|---|---|
| `{{ url }}/ui#jobs&edit={{ id }}` | `{{ url }}/ui/jobs?edit={{ id }}` |
| `{{ url }}/ui#logs&job={{ id }}` | `{{ url }}/ui/logs?job={{ id }}` |
| `{{ url }}/ui#logs&job={{ id }}&exec={{ id }}` | `{{ url }}/ui/logs?job={{ id }}&exec={{ id }}` |

### Language strings (static help links)

- `src/oxl_ansible_webui/aw/config/languages/{en,de,es}.py`:
  `'/ui/system#admin'` → `'/ui/system/admin'`.

---

## 4. Phase 0 — E2E test hardening (pre-start)

> **Recommendation: do this FIRST.** Establish a stable, green, coverage-rich e2e baseline on the
> **current** app before touching any frontend code. This turns the migration into a
> "behavior-preserving" refactor: after each migration phase the same tests (with URLs updated via
> a single route-map) must stay green, which gives immediate, automated regression feedback.

### 4.1 Why before the migration

1. **Freeze current behavior.** The current e2e tests (`test/integration/webui/main.py`) are
   monolithic, hash-URL-hardcoded, and have many `# todo:` gaps (job-execution, logs content,
   permission CRUD, env copy, etc.). If we migrate first and the tests break, we can't tell
   "migration bug" from "test never covered this".
2. **URL indirection.** Today's tests hardcode `#jobs`, `#logs`, `#dashboard`, … inline. If we
   first extract a single **route map** (hash → URL), then updating it after the migration is a
   one-line change per route and the assertion logic stays untouched.
3. **Incremental safety net.** The SvelteKit migration will be done in phases; a reliable e2e gate
   lets each phase land independently and be verified in CI.

### 4.2 Current e2e setup (facts)

- `test/integration/webui/main.py` — a single 415-line Python script, **no test framework**
  (plain functions + `assert` + a `main()`), driven by `scripts/test_webui.sh`.
- Stack: `selenium` + **`selenium-wire`** (a patched fork, pinned `blinker<1.8.0`, "for
  >python3.11 usage") + `chromedriver-autoinstaller` + headless Chrome.
- `selenium-wire` is used **only** to inspect network requests and assert every sub-request returns
  `200/304` (catches broken API calls). Console SEVERE logs are also asserted.
- A second file `test/integration/auth/saml.py` covers SAML login but is **disabled in CI**
  (commented out in `.github/workflows/test_frontend.yml` — `mocksaml.com` unreliable).
- CI runs `scripts/test_webui.sh` with up to 3 retries (`test_frontend.yml`).
- Known gaps / brittle parts: heavy `sleep()` instead of real waits, `document.execCommand`
  text-injection, `JS click()` injection, no screenshots/videos on failure (only a single
  `error.png`), no per-case isolation.

### 4.3 Decision: move to webdriver.io (WDIO) — **DECIDED**

**Decision: switch to webdriver.io (TS).** Rationale:

| | Keep Python + Selenium (refactor into pytest) | Move to **webdriver.io (WDIO)** in TS |
|---|---|---|
| Fit with stack | Two test languages (Python + TS) | Matches the SvelteKit/TS frontend |
| Network inspection | `selenium-wire` fork (maintenance risk) | Native CDP (`devtools`), `browser.mock()`, `Network.responseReceived` |
| Chrome driver | `chromedriver-autoinstaller` (network/version risk) | DevTools protocol — no separate driver |
| Test DX | Manual asserts, manual reporting | Built-in runner, assertions, reporters, retries, screenshots/video |
| Console-log assert | `driver.get_log('browser')` | `@wdio/devtools-service` / CDP log capture |
| Effort | Low (refactor in place) | Medium (new runner + re-implement checks) |

- (a) the current `selenium-wire` fork is a real maintenance liability,
- (b) WDIO's DevTools support removes chromedriver + the wire fork,
- (c) it integrates naturally with the JS/TS frontend tooling we're moving toward anyway,
- (d) it gives us first-class assertions/retries/screenshots/video for a much more robust safety net.

Use a **strangler pattern**: add WDIO alongside, port the existing checks + fill the coverage gaps,
run **both** suites green on the current app, then retire the Python Selenium suite once WDIO
reaches parity (before or during the migration).

### 4.4 Phase 0 tasks

1. **Centralize the route map** (even if we stay on Selenium for now): a single dict/const mapping
   logical pages → URL (`'jobs': '#jobs'` now, `'jobs': '/ui/jobs'` later). All tests reference
   logical names, never raw URLs.
2. **Scaffold WDIO** (per §4.3):
   - Scaffold `@wdio/cli` + `@wdio/local-runner` + a framework (Mocha) + `@wdio/spec-reporter`
     (+ optional `@wdio/allure-reporter`, `@wdio/devtools-service`, `@wdio/screenshot-compare-service`).
   - Port `_check_requests` (network status assertion) via CDP `Network.responseReceived` /
     `browser.mock()`, and `_check_console_logs` via CDP log capture.
   - Configure Chrome via DevTools (`devtools` automation protocol) — no chromedriver.
3. **Replace `sleep()` with real waits**: `waitForClickable`/`waitForDisplayed` and, crucially, a
   **"page loaded" condition** that works both now (`#loaded` element) and after the migration
   (SvelteKit hydration — e.g. wait until the app root is interactive / a data attribute is set).
4. **Split into suites**: login, navigation (all pages/tabs), list views, forms/actions
   (create/edit/clone/delete), auth/saml, logout.
5. **Fill the `# todo:` coverage gaps** (at minimum): job-execution start/stop, logs-view content,
   permission create, vault-encrypt, repo add static/git, credential clone/delete.
6. **Stable failure artifacts**: screenshots + video + console/network logs on failure; CI retries.
7. **Re-evaluate the disabled SAML e2e**: run against a local/containerized IdP (mock SAML) instead
   of `mocksaml.com`, and re-enable in CI.
8. **Freeze the baseline**: both suites green on the current app; commit this as the pre-migration
   reference. Tag it so a future `git bisect` can compare.

### 4.5 Exit criteria for Phase 0

- [ ] One route map is the single source of truth for all page URLs.
- [ ] e2e suite runs in CI with real waits + failure artifacts + retries.
- [ ] Coverage gaps filled (list above) and green.
- [ ] WDIO suite green; Python Selenium suite retired (or kept in parallel until parity).

---

## 5. Migration steps

> Each phase keeps the app buildable and the Phase-0 e2e suite green (updating the route map when
> URLs change).

1. **Scaffold SvelteKit** — config files, `app.html`, `app.css`, `+layout`, `ssr = false`. Get an
   empty shell building with `vite build` and served by Django for `/ui/*`.
2. **Move shared code** to `src/lib/` (api, translate, stores, style, flowbite-custom, all leaf
   components) — keep compiling via `svelte-check`.
3. **Build the shell** (`+layout.svelte`): Nav + Footer + `$share` bootstrap + dark mode.
4. **Create routes** + wire home/system tab bars as layouts; render existing list components in
   each `+page.svelte`.
5. **Replace hash logic** with `$page`/`goto`/`replaceState` in `Jobs`, `Logs`, `JobExecution`,
   `JobUtils`; delete hash helpers from `util/main.ts`.
6. **Backend**: SPA catchall view, `?next=` redirects, settings/template cleanup, dynamic CSP.
7. **Build pipeline**: simplify `scripts/frontend/*`.
8. **Update email templates + language files** URL strings.
9. **Update tests**: flip the route map to the new URLs; verify green.
10. **Run** `make lint`, `make test-unit`, WDIO e2e, `make test-auth`.

---

## 6. Frontend changes (detailed)

### 6.1 Build config

1. **`package.json`** — add `@sveltejs/kit`, `@sveltejs/adapter-static`. Keep
   `@sveltejs/vite-plugin-svelte`, `svelte`, `vite`, `tailwindcss`, `postcss*`, `flowbite-svelte`,
   `flowbite-svelte-icons`, `flowbite`, `echarts`, `svelte-check`, TS. Scripts: `dev` → `vite dev`,
   `build` → `vite build`, `check` → `svelte-check`.
2. **`svelte.config.js`**:
   ```js
   import adapter from '@sveltejs/adapter-static';
   import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';
   export default {
     preprocess: vitePreprocess(),
     kit: {
       adapter: adapter({
         pages: '<django static dist dir>',   // e.g. ../src/oxl_ansible_webui/aw/static_dev/dist
         assets: '<django static dist dir>',
         fallback: 'index.html',               // pure client-rendered SPA routing
         precompress: false,
         strict: true
       })
     }
   };
   ```
3. **`vite.config.ts`** — replace multi-entry config with:
   ```ts
   import { sveltekit } from '@sveltejs/kit/vite';
   import { defineConfig } from 'vite';
   export default defineConfig({ plugins: [sveltekit()] });
   ```
4. **`tsconfig.json`** — `extends: "./.svelte-kit/tsconfig.json"`.
5. **`src/app.html`** — the single shell (merges `templates/base.html` + `Head.svelte`): title,
   meta viewport/robots/color-scheme, CSP, global.css + tailwind link, `<noscript>`,
   `%sveltekit.head%`/`%sveltekit.body%`, plus an inline pre-paint dark-mode script (like
   openwrt-controller's `app.html`) to replace the late `setDarkLightMode()` call.
6. **`src/app.css`** — tailwind directives (from `src/tailwind.css`).
7. **Login bundles (kept):** the login pages stay Django-rendered (§6.4), so `login.ts` /
   `login_saml.ts` are built separately from the SvelteKit SPA. Keep a trimmed legacy multi-entry
   Vite build (only `login` + `login_saml`, importing the moved `src/lib/**` components) that runs
   alongside `vite build` and emits `login.js` / `login_saml.js` into `/static/dist/`.

### 6.2 Routing / URL logic

- Delete from `src/util/main.ts`: `getURLHash*`, `setURLHashParams`, `storeRedirectHash`,
  `getStoredRedirectHash`, `redirectTo`, `URL_HASH_*`. Keep `hashString`, `isSet`, `capitalize`,
  `rsplit`, `escapeQuotes`, `arraysEqual`, `clickToCopy`, `saveToClipboard`.
- Use `$app/navigation` (`goto`, `replaceState`) + `$app/stores` (`$page`).
- `Jobs.svelte`: `editJob`/`openExecutionPrompt` → `goto('/ui/jobs?edit=' + id)` / `?exec=`;
  `openModalByURL` reads `$page.url.searchParams`; the `updateURLHash` effect → `replaceState` to
  strip params when modals close.
- `Logs.svelte`: `openExecutionLogs` → `replaceState('/ui/logs?job=...&exec=...')`;
  `openLogsByURL` reads `$page.url.searchParams` (`job`, `exec`); rerun/edit → `goto(...)`.
- `JobExecution.svelte` / `JobUtils.ts`: replace `setURLHashParams` / `redirectTo`.

### 6.3 Shell & bootstrap

- `+layout.svelte` replaces `main.ts` + `Nav.svelte` + `Footer.svelte`: renders `Nav`, `<slot/>`,
  `Footer`; `onMount` fetches `/api/frontend/info` + `/api/frontend/lang` into `$share` (logic
  currently in `Nav.svelte`).
- `Nav.svelte`: replace `href="/ui"`/`href="/ui/system"` with SvelteKit `<a>` + active state from
  `$page.url.pathname`; logout stays a POST form to `/o/`.
- Language/dark-mode: replace `location.reload()` with reactive store updates (no full reload) —
  dark mode toggles the `dark` class via the theme store; language change updates `$share.lang`
  and re-fetches translations. Keep a reload only as a last-resort fallback (e.g. the existing
  "translations not loaded" retry).

### 6.4 Login (stays under `/a/`, Django-rendered)

- **Decision:** keep all auth logic under `/a/`. Login is **not** part of the SvelteKit route tree.
- `/a/login/` and `/a/login/fallback/` remain Django pages (`LoginView`) that mount the existing
  Svelte `Login.svelte` / `LoginSAML.svelte` components via the existing `login.ts` /
  `login_saml.ts` entries (kept as small standalone Svelte entries, not SvelteKit routes).
- Form POST targets stay: `/a/login/` (Django `LoginView`), `/a/saml/init/`, logout `/o/`, password
  change `/a/password_change/`. `getCSRFFormTokenHTML()` already reads the `csrftoken` cookie.
- `?next=` is appended by Django when redirecting unauthenticated users to `/a/login/`, so deep
  links survive login (replaces the `sessionStorage` hash hack).
- `LOGIN_URL_DEFAULT/FALLBACK/SAML` + `sso` branching stay unchanged.
- Consequence: `login.ts`/`login_saml.ts` + `Login.svelte`/`LoginSAML.svelte` are **kept** (see
  §6.5 cleanup — they are NOT deleted), while `main.ts`/`home.ts`/`system.ts` are removed.

### 6.5 Cleanup

- Delete `src/main.ts`, `home.ts`, `system.ts` (superseded by the SvelteKit shell/routes).
- **Keep** `src/login.ts`, `src/login_saml.ts` (login pages stay Django-rendered under `/a/`).
- Delete `src/base/Home.svelte`, `src/base/System.svelte` (replaced by layouts).
- Move `src/base/**` → `src/lib/components/**`, `src/util/**` → `src/lib/**`,
  `src/flowbite-custom/**` → `src/lib/flowbite-custom/**` (kept for now).

---

## 7. Backend changes

### 7.1 URLs (`aw/urls.py` + `aw/views/main.py`)

Replace UI view routes with a SPA catchall:

- Remove `path('ui', home)`, `path('ui/system', system)`, `re_path(r'^ui/*', not_implemented)`.
- Add `re_path(r'^ui/.*', spa)` (login-required, serves the SPA shell `index.html`).
- The `/a/*` auth routes (`/a/login/`, `/a/login/fallback/`, `/a/saml/*`, `/a/password_change/`)
  and `/o/` logout stay **unchanged** (auth stays under `/a/`).
- `spa` view (`@login_required` + `ui_endpoint_wrapper`) returns the built `index.html`:
  - **(a) Recommended:** read `aw/static_{dev,prod}/dist/index.html` and return it;
  - **(b)** keep a tiny `templates/spa.html` referencing the SvelteKit entry asset.
- `ui_endpoint_wrapper` redirects unauthenticated users to
  `LOGIN_PATH + '?next=' + quote(request.path)` (replaces the `sessionStorage` hash hack).

### 7.2 Settings (`aw/settings.py`, `aw/config/hardcoded.py`)

- `LOGIN_REDIRECT_URL = '/ui/dashboard'`.
- `/a/login/` stays the visible login page (Django `LoginView`) — no change to
  `LOGIN_PATH`/`LOGOUT_PATH`. `ui_endpoint_wrapper` redirects to `/a/login/?next=...`.
- **Asset path — DECIDED:** keep `/static/dist/...`. `STATIC_URL` stays `/static/`; configure
  SvelteKit `paths.assets = '/static/dist/'` (or equivalent) so the `_app` output is served under
  `/static/dist/_app/`, and point `adapter-static`'s `pages`/`assets` at the existing
  `aw/static_{dev,prod}/dist` dir (already in `STATICFILES_DIRS`).

### 7.3 CSP — **DECIDED: generate dynamically**

- The current CSP (`script-src-elem 'self' 'sha256-…'`) lives in `templates/base.html` +
  `Head.svelte`; after the move the SPA shell's CSP lives in `src/app.html`.
- SvelteKit injects its client runtime (and any inline scripts). **Do not hand-maintain hashes.**
  Generate the CSP at **build time**: a post-build step parses the emitted `index.html`, computes
  the `sha256` of each inline `<script>`, and injects/patches the `script-src-elem` directive
  (either into the CSP `<meta>` in `index.html`, or as a `Content-Security-Policy` HTTP header
  emitted by Django — header is preferable since it also covers the Django-served login pages).
- Keep `strict-dynamic`/nonce out of scope; hashes are sufficient for the current model.

### 7.4 Templates

- Delete `templates/home.html`, `templates/system.html` (superseded by the SPA shell).
- **Keep** `templates/registration/login.html` (login stays under `/a/`, §6.4), `templates/base.html`
  (still used by the login pages), `templates/fallback.html`, `snippets/handle-form-errors.html`,
  email templates, `legacy/**`.

---

## 8. Build pipeline changes (`scripts/frontend/`)

- `build_base.sh`: replace the multi-bundle copy + `sed` cross-import rewrite with a single
  `npm run build` (SvelteKit) → copy `build/` to the Django static dist dir.
- `build.sh`: keep the `touch .update_now` change-detection wrapper.
- `validate_prod_build.sh`: replace `APPS=('main' 'login' 'home' 'system' 'login_saml')` with a
  check for `index.html` (fallback) + `_app/` assets.
- `build_tailwind.sh`: verify `tailwind.min.css` is still produced at the expected path.

---

## 9. Decisions & remaining risks

Resolved decisions (from discussion):

| # | Topic | Decision |
|---|---|---|
| 1 | Asset path | Keep `/static/dist/...` (SvelteKit `paths.assets = '/static/dist/'`). |
| 2 | Login location | Keep **all auth under `/a/`**; login stays Django-rendered (not an SPA route). |
| 3 | CSP | Generate dynamically at build time (compute inline-script hashes from the emitted `index.html`). |
| 4 | `location.reload()` | Replace with reactive store updates; keep reload only as a last-resort fallback. |
| 5 | iframe tabs | OK as-is (`X_FRAME_OPTIONS = 'SAMEORIGIN'`); just verify under new sub-routes. |
| 6 | Search param | **Out of scope** — keep search client-side only (flowbite `Table` doesn't drive the URL). |
| 7 | `flowbite-custom` | Keep for now (move to `src/lib/flowbite-custom/`). |
| 8 | e2e framework | Switch to **webdriver.io** (strangler pattern, retire Selenium after parity). |

Remaining risks to watch during implementation:

- **CSP** is still the trickiest regression risk — ensure the dynamic hash generation covers the
  SvelteKit runtime *and* the Django-served login pages (prefer a CSP **header** over a `<meta>`).
- **Two builds** (SvelteKit SPA + login bundles): keep the login bundle build isolated and simple
  to avoid duplicated/shared-component drift.
- **`flowbite-custom` + SvelteKit** coexistence: expected fine (plain Svelte components) but confirm
  during the shell phase.
- **WDIO network-status assertion**: re-implementing the old `selenium-wire` checks via CDP is the
  main Phase-0 effort; keep the Python suite until parity.

---

## Reference

- SvelteKit SPA setup (same as requested): `O-X-L/openwrt-controller` → `server/frontend/`
  (`svelte.config.js` with `adapter-static` `fallback: 'index.html'`, `strict: true`).
