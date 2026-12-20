# agent-crew-plugin factory

Builds an [Agent Crew](https://comobytes.github.io/agent-crew-releases/) plugin from a description of the problem: spec (you approve it) → implement → verify → review. The plugin is left switched off.

## Use it

1. In Agent Crew, **Toolkit → Workflows → Import Open Factory**, enter `comobytes/agent-crew-workflows/factories/agent-crew-plugin`. With an Agent Crew version that only takes local folders, clone this repository and enter the folder's absolute path.
2. Start a task with the `agent-crew-plugin` workflow and describe the plugin.

You need GitHub access to `comobytes/agent-crew-plugin-template`, which is private.

Import again after an update: agents already saved keep their old text.

## Update the guide

The guide in `workers/*/worker.md` is copied from `skills/author-plugin/SKILL.md` in Agent Crew. Do not edit it here. Change the skill, then:

```bash
python3 generate.py <agent-crew checkout>          # rewrite the workers
python3 generate.py <agent-crew checkout> --check  # fail if they are out of date
```

The format follows [open-factory-spec](https://github.com/warpdotdev/open-factory-spec) as Agent Crew's importer reads it (`schemaVersion: v1alpha1`, no `repositories`). It does not validate against version 0.2.0 of the spec.
