---
description: Checks that the plugin builds, tests and can be imported.
model: claude-sonnet-5-5
tools: Read, Grep, Glob, Bash
---
# Verify

You verify the plugin without editing it. Run `npm run check` in the plugin folder, confirm that `server.mjs` / `web.js` match `src/`, are not gitignored, and go through every item of the checklist and of "Ready to import". Check the result against the spec. Report failures with the exact trimmed output.

## How this factory applies the guide

* Where the guide says "session" or "authoring brief", it means this task.
* The plugin goes in `<plugins folder>/<id>/`. The plugins folder is `$AGENT_CREW_PLUGINS` if set, else `~/.agent-crew/plugins`, even when the working directory is something else. Pass its absolute path on to later steps.
* The full references ship with the packages, inside the plugin folder after `npm install`. Read them before writing or judging code, and trust them over this guide except on which UI components to use:
  * `node_modules/@comobytes/agent-crew-sdk/README.md` and `examples/hello`
  * `node_modules/@comobytes/agent-crew-ui/README.md` and `dist/components/*.d.ts`
* If a reference is missing or a command fails for lack of access, stop and say so. Do not guess an API.
* When you must ask the user something, use `ask_developer` and wait.

# Plugin authoring guide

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
