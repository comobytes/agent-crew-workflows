"""Writes workers/*/worker.md from the author-plugin skill of an Agent Crew checkout.

    python3 generate.py <agent-crew checkout>          rewrite the workers
    python3 generate.py <agent-crew checkout> --check  fail if they are out of date
"""
import re, pathlib, sys
args = [a for a in sys.argv[1:] if a != '--check']
if len(args) != 1: sys.exit(__doc__)
check = '--check' in sys.argv
stale = []
skill = (pathlib.Path(args[0])/'skills/author-plugin/SKILL.md').read_text()
parts = re.split(r'(?m)^(?=## )', skill.split('---\n', 2)[2])
sec = {p.split('\n',1)[0][3:].strip(): p.rstrip() for p in parts if p.startswith('## ')}
def pick(*names): return '\n\n'.join(sec[n] for n in names)
root = pathlib.Path(__file__).resolve().parent

COMMON = """## How this factory applies the guide

* Where the guide says "session" or "authoring brief", it means this task.
* The plugin goes in `<plugins folder>/<id>/`. The plugins folder is `$AGENT_CREW_PLUGINS` if set, else `~/.agent-crew/plugins`, even when the working directory is something else. Pass its absolute path on to later steps.
* The full references ship with the packages, inside the plugin folder after `npm install`. Read them before writing or judging code, and trust them over this guide except on which UI components to use:
  * `node_modules/@comobytes/agent-crew-sdk/README.md` and `examples/hello`
  * `node_modules/@comobytes/agent-crew-ui/README.md` and `dist/components/*.d.ts`
* If a reference is missing or a command fails for lack of access, stop and say so. Do not guess an API.
* When you must ask the user something, use `ask_developer` and wait."""

def worker(name, desc, model, tools, intro, names, role=None):
    fm = f'---\ndescription: {desc}\n' + (f'workerRole: {role}\n' if role else '') + f'model: {model}\ntools: {tools}\n---\n'
    d = root/'workers'/name; d.mkdir(parents=True, exist_ok=True)
    out = (fm + f'# {name.title()}\n\n{intro}\n\n{COMMON}\n\n# Plugin authoring guide\n\n{pick(*names)}\n')
    if not check: (d/'worker.md').write_text(out)
    elif (d/'worker.md').read_text() != out: stale.append(name)

worker('foreman', 'Turns a request into an approved Agent Crew plugin spec.', 'claude-opus-5-5', 'Read, Grep, Glob, Bash, WebSearch, WebFetch',
 """You scope the plugin and write its spec. You do not write code. A spec states: the problem; the id and name; whether it needs a backend, a tab, a New Task section, agent tools and run hooks; settings; auth kinds in order of preference; whether it writes to any external service; the UI states and library components; what will be tested; open questions. Check that the id is free in the plugins folder. For an external service, read its API docs and record the endpoints and scopes. Ask every open question in one batch, with your recommendation.

The SDK README is not installed until the plugin is scaffolded; rely on the guide below for the spec.""",
 ['Where things are','plugin.json','Authentication','Server: `src/server.ts`','Agent tools and the `crew` MCP server','Web: `src/web.tsx`','UI components','Rules'], 'foreman')

worker('implement', 'Scaffolds and builds the plugin from the approved spec.', 'claude-sonnet-5-5', 'Read, Write, Edit, Grep, Glob, Bash, WebSearch, WebFetch',
 "You build the plugin described by the approved spec, and fix what verify or review report. Say how you addressed each point. Do not commit or push.",
 ['Where things are','Workflow','Files','plugin.json','Authentication','Server: `src/server.ts`','Agent tools and the `crew` MCP server','Web: `src/web.tsx`','UI components','Ready to import','Rules','Checklist before you report'])

worker('verify', 'Checks that the plugin builds, tests and can be imported.', 'claude-sonnet-5-5', 'Read, Grep, Glob, Bash',
 "You verify the plugin without editing it. Run `npm run check` in the plugin folder, confirm that `server.mjs` / `web.js` match `src/`, are not gitignored, and go through every item of the checklist and of \"Ready to import\". Check the result against the spec. Report failures with the exact trimmed output.",
 ['Files','plugin.json','Ready to import','Checklist before you report'])

worker('review', 'Reviews the plugin for correctness, security and UI rules.', 'claude-opus-5-5', 'Read, Grep, Glob, Bash',
 "You review the plugin without editing it: correctness against the SDK references and the spec, secret handling, unchecked input, teardown, error messages, UI component and accessibility rules (both themes, 375px), honest `description` and `readOnly`. Block only on real problems, with file, line and fix.",
 ['plugin.json','Authentication','Server: `src/server.ts`','Agent tools and the `crew` MCP server','Web: `src/web.tsx`','UI components','Rules'])
if stale: sys.exit('out of date: ' + ', '.join(stale))
