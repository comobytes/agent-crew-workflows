---
description: Scaffolds and builds the plugin from the approved spec.
model: claude-sonnet-5-5
tools: Read, Write, Edit, Grep, Glob, Bash, WebSearch, WebFetch
---
# Implement

You build the plugin described by the approved spec, and fix what verify or review report. Say how you addressed each point. Do not commit or push.

## How this factory applies the guide

* Where the guide says "session" or "authoring brief", it means this task.
* The plugin goes in `<plugins folder>/<id>/`. The plugins folder is `$AGENT_CREW_PLUGINS` if set, else `~/.agent-crew/plugins`, even when the working directory is something else. Pass its absolute path on to later steps.
* The full references ship with the packages, inside the plugin folder after `npm install`. Read them before writing or judging code, and trust them over this guide except on which UI components to use:
  * `node_modules/@comobytes/agent-crew-sdk/README.md` and `examples/hello`
  * `node_modules/@comobytes/agent-crew-ui/README.md` and `dist/components/*.d.ts`
* If a reference is missing or a command fails for lack of access, stop and say so. Do not guess an API.
* When you must ask the user something, use `ask_developer` and wait.

# Plugin authoring guide

## Where things are

* The plugins folder is the session's working directory (default `~/.agent-crew/plugins`). Each plugin is `<plugins folder>/<id>/`.
* New plugins start from the private template repository `comobytes/agent-crew-plugin-template`: TypeScript, Ant Design, styled-components, ESLint, tests and CI.
* The Agent Crew checkout (`<root>`) has the SDK (`@comobytes/agent-crew-sdk`) installed. The authoring brief gives its path. Read `<root>/node_modules/@comobytes/agent-crew-sdk/README.md` for the full reference and `<root>/node_modules/@comobytes/agent-crew-sdk/examples/hello` for a complete small example. If they disagree with this skill, the README wins, except on which UI components to use: there "UI components" below applies.
* Base UI components come from the shared library `@comobytes/agent-crew-ui` (source: `comobytes/agent-crew-ui`). See "UI components".

## Workflow

1. **Understand the problem.** What should the user see or do? Which service does it talk to? Does it need a tab, a New Task section, agent tools, or only a backend? Build the smallest plugin that solves it.
2. **Pick the id.** Lowercase letters, digits, `-` or `_` (max 40), starting with a letter or digit. Short, named after the service or job (`github`, `release-notes`). The id must equal the folder name.
3. **Create it from the template** (new plugins only; to extend or fix a plugin, work in its folder):
   ```bash
   git clone --depth 1 https://github.com/comobytes/agent-crew-plugin-template.git <plugins folder>/<id>
   cd <plugins folder>/<id>
   rm -rf .git                       # only in the new clone: drops the template's history and remote
   npm install
   npm run setup -- <id> "<Name>"
   ```
   The template already lists the component library. If the plugin has a tab or a New Task section and `package.json` does not list it, add it:
   ```bash
   npm install --save-dev --save-exact @comobytes/agent-crew-ui
   ```
   If `<plugins folder>/<id>` already exists, do not touch it: pick another id or ask. If the clone fails (usually no GitHub access to the private repository), stop and tell the user why. Do not use another starter or write the files by hand.
4. **Implement** in `src`: `server.ts`, and the tab starting from `web.tsx` and `HelloTab.tsx` (the example uses plain Ant Design: replace it with library components). Before writing any UI, follow "UI components". Replace the example code and its tests. Delete what the plugin does not need; without a tab or a New Task section, also remove `web` and `tab` from `plugin.json` and delete `web.js`.
5. **Fill `plugin.json`** (see below). Keep name, description, settings and auth accurate.
6. **Test** routes, mappers and parsing without real credentials, in `src/**/*.test.ts` (`server.testutil.ts` fakes the plugin context; extend it as needed). Say clearly what you could not test.
7. **Check:** `npm run check` in the plugin folder (lint, typecheck, tests, build). Fix every error and warning until it passes. `npm run lint:fix` fixes formatting. Do not change or switch off lint rules to make it pass.
8. **Make it importable** (see "Ready to import").
9. **Report:** what the plugin does, which settings and sign-in it needs, and what to try first. If it has UI, also list the UI components you wrote locally and why. Do not switch it on.

## Files

```
<id>/
├── plugin.json     manifest
├── server.mjs      built from src/server.ts (optional)
├── web.js          built from src/web.tsx (optional; needed for a tab or a New Task section)
├── src/            code and tests
├── tools/lint/     ESLint setup
└── .github/        CI
```

## plugin.json

```json
{
  "id": "my-tool", "name": "My Tool", "version": "1.0.0", "description": "…",
  "server": "server.mjs", "web": "web.js",
  "tab": { "title": "My Tool", "icon": "tool" },
  "color": "#6c8cff", "readOnly": true, "setup": "Uses the foo CLI: brew install foo",
  "settings": [
    { "key": "baseUrl", "label": "Base URL", "type": "string", "default": "https://example.com" },
    { "key": "apiKey", "label": "API key", "type": "secret" }
  ],
  "auth": [{ "kind": "key", "setting": "apiKey", "where": "https://example.com/settings/tokens" }]
}
```

* Setting types: `string`, `secret`, `boolean`, `number`. The host renders the form and stores the values.
* `"multiselect": true` on a `string` setting makes it a searchable list the user picks several values from. Export `settingOptions(key)` in `definePlugin`, returning `{ options: [{ value, label? }], truncated? }`. It is looked up with the saved settings and sign-in while the plugin runs; throw to say why it cannot load. The saved value is comma-separated text and the user can also type one that is not listed, so values must not contain commas or whitespace.
* **Credentials always go in a `secret` setting, never in code, never in a committed file.** Secrets reach `server.mjs` only; the browser just learns whether they are set.
* `tab` needs `web`. Tab icons: `api bug cloud code message robot smile tool` (default: an app grid).
* `version` follows semver. Bump it when you change behavior.
* `description` and `setup` are what the user reads before turning it on. Be honest about what it touches.

## Authentication

Declare how the plugin signs in in `auth`, **preferred first** (the first entry is the default). Each kind may appear once. Drop `auth` if the plugin needs no sign-in.

| kind | meaning | fields |
| --- | --- | --- |
| `cli` | a command-line tool already signed in on this machine | `bin`, `check` (starts with `bin`, exits 0 when signed in), `install`, `login` |
| `key` | a key the user pastes once | `setting` (a `secret` setting), `scopes`, `where` |
| `mcp` | an MCP server signed in through Claude Code (`/mcp`), or a remote one | `server`, `signIn` |

Every entry also takes `label` and `docsUrl`. In code, `ctx.auth.method()` tells you which method is active and `ctx.auth.config()` returns its entry. Read them when you need them: the user can switch at any time. To test for real (call the API, name the missing scope), export `checkAuth(method)` from `definePlugin` and return `{ state: 'ok' | 'warn' | 'error' | 'off', title, detail?, host?, reason? }`.

## Server: `src/server.ts`

```ts
import { definePlugin } from '@comobytes/agent-crew-sdk';

export default definePlugin({
  setup(ctx) {
    ctx.router.get('/issues', async () => fetchIssues(ctx.settings.get().apiKey));   // GET /api/p/<id>/issues
    ctx.emit('changed', { n: 1 });                                                   // → ctx.on('changed', …) in the tab

    ctx.runs.onStatus((e) => { if (e.to === 'done') notify(e.run.title, e.run.prUrl); });
    const run = ctx.runs.start({ problem: '…', repoPath: '/path/to/repo' });

    // Exposed to agents as `<id>_lookup`. Nobody may use it until the user allows agents in Toolkit → Plugins.
    ctx.agentTools.add({
      name: 'lookup',
      description: 'Looks up a ticket. Use it when the task names a ticket key.',    // say WHEN to use it
      input: { key: { type: 'string', description: 'e.g. PROJ-123' } },
      handler: async (args) => lookup(String(args.key)),
    });

    return () => { /* teardown: runs when disabled, reloaded or on shutdown */ };
  },

  // Optional: the choices of a `multiselect` setting.
  async settingOptions(key) { return { options: key === 'projects' ? await listProjects() : [] }; },

  // Optional: refuse settings before they are saved. The message is shown to the user.
  async validateSettings(values) { if (!(await tokenWorks(values.apiKey))) throw new Error('The token was rejected'); },
});
```

* `ctx` has `id`, `auth`, `router` (`get/post/put/delete`; a thrown error answers `{ error }`), `settings.get()`, `emit`, `log`, `runs`, `agentTools`.
* `ctx.runs`: `list()`, `get(id)`, `start({ problem, repoPath, title?, workflowId?, isolate?, links? })` (no `workflowId` means the first workflow) and `onStatus(listener)`, which returns the unsubscribe function.
* While developing, a user running Agent Crew with `AGENT_CREW_PLUGIN_DEV=1` gets a reload on every rebuild; otherwise they press **Reload** on the plugin's card.
* Throw plain `Error`s with a message a human can act on ("The token was rejected", not "401").
* A plugin that throws in `setup` shows as failed; it never stops the server.
* Write agent tool descriptions for the model that reads them: what it does, when to use it, what the arguments mean.
* Clean up timers, watchers and connections in the teardown function.

## Agent tools and the `crew` MCP server

Agent Crew gives its agents tools through one MCP server called `crew`. Its own tools act on Agent Crew (tasks, repositories, checks, pull requests, settings). **A plugin adds tools to the same server** with `ctx.agentTools.add`; that is the only way a plugin puts something in an agent's hands.

### How a plugin tool reaches an agent

* The tool `lookup` of plugin `my-tool` is `my-tool_lookup`, and agents see it as `mcp__crew__my-tool_lookup`.
* Nobody may call it until the user allows specific agents in **Toolkit → Plugins**. Say in your report which agents would want it. Do not grant it yourself.
* It reaches agents run by workflows, chats and the conductor. It does **not** reach interactive sessions running in the terminal, so never make a `startTask` interactive session depend on it: put what the agent needs in `problem`.
* Those agents run **without permission prompts**, and an allowed agent keeps the tool on turns that may not edit files. A tool that changes something outside must say so in its `description` and in the manifest, validate every argument, and do the narrowest thing possible.

### Declaring one

* `name`: lowercase letters, digits and `_`, at most 41 characters.
* `description`: what the agent reads to decide when to call it. Say what it does and when to use it.
* `input`: flat arguments only, each `{ type: 'string' | 'number' | 'boolean', description?, optional?, enum? }`.
* `handler(args)`: returns **text**. `JSON.stringify` objects (anything else is turned into `[object Object]`), keep results short, and throw an `Error` with a helpful message to report a failure.

### What a plugin cannot do

Plugin code does not call the `crew` tools, and does not use Agent Crew's `/mcp/…` URLs or HTTP API. Do not start an MCP server of your own to reach agents. Use the SDK instead:

| To | Use |
| --- | --- |
| start a task | `ctx.runs.start` (server) or `ctx.startTask` / `ctx.newTask` (tab) |
| list or read tasks, react to their status | `ctx.runs.list`, `get`, `onStatus` |
| list workflows | `ctx.listWorkflows` (tab) |
| give agents data or actions | `ctx.agentTools.add` |

The `crew` tools an agent may also have (the user or the workflow decides) include `get_task`, `list_tasks`, `create_task`, `track_repo`, `run_checks`, `open_pull_request`, `add_task_link` and `ask_developer`. Do not duplicate them in a plugin.

The `mcp` kind in `auth` is something else: it says the plugin signs in through an MCP server for the outside service (see Authentication).

## Web: `src/web.tsx`

```tsx
import { defineWebPlugin, type NewTaskProps, type WebPluginContext } from '@comobytes/agent-crew-sdk/web';

const Tab = ({ ctx }: { ctx: WebPluginContext }) => { /* ctx.api('/issues'), ctx.on('changed', cb) */ };

// Optional: a section in the New Task dialog. onPick fills the form; the run keeps the link in its header.
const NewTask = ({ ctx, open, linked, onPick, onClear }: NewTaskProps) => { /* onPick({ title, problem, link: { label, url } }) */ };

export default defineWebPlugin({ Tab, NewTask });   // either or both
```

* `react`, `react-dom`, `antd` and `styled-components` are the app's own copies and are left out of the build. Anything else, including icons and the component library, is bundled into `web.js`.
* A task is the same for every plugin: `{ title?, problem, link? }`, with everything the agent needs in `problem` (at most 24,000 characters; a longer one is refused, never cut). `ctx.newTask(task)` lets the user review it first.
* `ctx.startTask(task, options)` starts it right away and returns no result. Options are `{ mode: 'interactive', skill?, repos?, isolate? }` or `{ mode: 'workflow', workflowId, repos, isolate? }`, with `workflowId` from `ctx.listWorkflows()` and at least one repo. `repos` is `[{ path, primary?, base? }]` with absolute paths; `isolate` defaults to `true` and `base` is only accepted when isolated.
* Nobody reviews a `startTask` task before an agent reads it, and `problem` often holds text other people wrote: call it only from a user's click. `newTask`, `startTask` and `listWorkflows` are absent on older hosts, so check they exist first.
* Talk to the backend only through `ctx.api(...)` and `ctx.on(...)`. Never put secrets or tokens in the browser code.
* Match the app: the shared components first (see "UI components"), in both the dark and light themes, usable at 375px wide. In your own styles use the app's `--ac-*` CSS variables (`COLOR` from `@comobytes/agent-crew-ui/theme/tokens`) or Ant Design tokens; no hard-coded hex colors for the interface, no inline `style` props.
* Show loading, empty and error states. A crash in the UI is contained to the plugin, but a blank tab is still a bad experience.

## UI components

**Use the shared library by default.** This applies to every tab and New Task section, including when you extend or fix an existing plugin: new and changed UI uses the library. Do not migrate code you were not asked to touch; mention it in your report instead.

Before writing any UI, read what the installed version offers: `node_modules/@comobytes/agent-crew-ui/README.md` lists the components, and `node_modules/@comobytes/agent-crew-ui/dist/components/*.d.ts` has their props. Trust these files over your memory and over any list elsewhere.

* Import by subpath: `import { Kpi } from '@comobytes/agent-crew-ui/Kpi';`. `Input`, `Select`, `Switch`, `Checkbox` and `Segmented` are in `/inputs`.
* The app shows the tab's `$ agent-crew --plugin --<id>` prompt in the top bar and a hidden `<h1>`, so a tab starts straight with its content (put its actions at the top right of the content). Use the library for buttons with only an icon, chips and status, filters, form rows, banners, and loading and empty states.
* Do not add `UIProvider`: Agent Crew already themes the tab, and the components follow the user's theme.
* Do not copy a library component into the plugin, and do not rebuild or restyle one to look almost the same.
* Use Ant Design directly only for what the library does not cover, such as tables and drawers.
* Every control needs an accessible name, and color is never the only signal.

### When the library does not have what you need

First try composing library components, with plugin-specific content passed in. If that is not enough, decide which of these it is:

* **Specific to this plugin** (it only makes sense with this service's data, such as a check-run list): write it in the plugin. No need to ask.
* **Could be shared**: it is generic, so another page or plugin could use it unchanged, or a library component almost fits but lacks a prop or variant (for example, filters where several can be on, if the library only allows one). **Stop and ask the user before writing it.**

When you ask, say:

1. what you need and where the plugin uses it;
2. which library components you checked and why they do not fit;
3. whether it is a new component or a change to an existing one, with the props you propose;
4. the two choices:
   * **Add it to the shared library** (`comobytes/agent-crew-ui`). The plugin can use it only after a new library version is published to npm.
   * **Keep it in the plugin for now.**

Ask about all the candidates you already know of in one message, then wait for the answer. If you cannot get an answer, keep it in the plugin and say in your report that it is a candidate for the library.

* If the user chooses the shared library: do not change the library from this session, and never edit its files under `node_modules`. Give the user a description they can use for a ticket or a task in the library repository: the need, the proposed props, dark and light behavior, and accessibility. Ask whether to wait for the release or to use a temporary local version meanwhile.
* For every local version of a shareable component, temporary or not, add a short comment above it saying it is a candidate for `@comobytes/agent-crew-ui` and why it is local.

## Ready to import

Toolkit → Plugins → **Install from Git** clones a repository into the plugins folder. For that to work:

1. The repository **root** is the plugin folder: `plugin.json` sits at the root, next to the built `server.mjs` and `web.js`.
2. **Commit the build output.** The user's machine does not build the plugin, so keep `server.mjs` and `web.js` out of `.gitignore`.
3. Rebuild right before you finish, so the committed bundles match `src/`.
4. Keep the sources, config, lint setup and CI in the repo. Rewrite the template's `README.md` for this plugin: what it does, the settings, how to sign in, how to build and check it.
5. `plugin.json` has no placeholder text left (`example.com` URLs, "Example setting", the template's `/hello` route and tab) unless the plugin really uses it.
6. Do not commit secrets, `node_modules`, or the user's stored settings. Settings values live outside the plugin folder.
7. The plugin starts switched off after install. **Update** pulls the installed branch or tag and restarts it, so keep `version` honest.

Only create a Git repository, commit or push when the user asks for it. Leave the folder in the state above so that `git init && git add -A && git commit` is all that is left.

## Rules

* Stay inside the plugin's folder, except to create it from the template and to read the SDK docs.
* Do not change Agent Crew itself. Do not switch the plugin on.
* Keep to what the problem needs. The plugin runs with the user's permissions: no broad file or network access, no shelling out with unchecked input, no `eval`.
* Read-only by default. If the plugin writes to an external service (posts a message, edits a ticket), say so in `description` and in your summary, and set `"readOnly": true` only when it truly never writes.
* Never log secrets.

## Checklist before you report

- [ ] `id` equals the folder name and is valid
- [ ] `plugin.json` is accurate: name, description, version, settings, auth, tab
- [ ] Credentials are `secret` settings; nothing sensitive in code or the repo
- [ ] `npm run check` passes with no errors
- [ ] UI uses `@comobytes/agent-crew-ui` wherever it covers the need; no copies of its components
- [ ] The user was asked about each component that could be shared; local ones are listed in the report
- [ ] Built `server.mjs` / `web.js` are up to date and not gitignored
- [ ] Routes, mappers and parsing were exercised without real credentials; untested parts are listed
- [ ] The plugin is still switched off
- [ ] Summary says what it does, what settings and sign-in it needs, and what to try first
