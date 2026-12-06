# OpenCode specifics

Start with [INSTALL.md](../INSTALL.md). This file only covers what's different in OpenCode.

## Choose your approach

You manage agent models in one of two ways. Pick one.

| Setup | What you get | Where |
|---|---|---|
| **orchestrator + worker** | This project's `orchestrator` plans and delegates to `worker`, `general` and `explore`, using its own protocol. | [Agents](#agents) and [Models](#models) below |
| **Model Router plugin** | `opencode-model-router` generates the `@fast`, `@medium` and `@heavy` agents and injects its own routing protocol. | [Model Router plugin](#model-router-plugin) below; skip [Agents](#agents) |

> [!WARNING]
> **Pick one.** Installing both gives the primary agent two competing routing protocols: `orchestrator` routes to `explore`, `worker` and `general`, while the plugin routes to `@fast`, `@medium` and `@heavy`. `orchestrator` also denies itself the `read`, `grep`, `glob` and `shell` tools that the plugin expects it to use. This project supports the setup you pick here, not a mix.

## Skills folder

Use `$HOME/.config/opencode/skills` as the destination. It works in both PowerShell and Bash.

## superpowers

Add the plugin to your global OpenCode config, `~/.config/opencode/opencode.json` or `opencode.jsonc`. Keep your existing settings.

For OpenCode 2.0.4 or later:

```json
{
  "plugins": ["superpowers@git+https://github.com/obra/superpowers.git"]
}
```

OpenCode V1 uses the key `plugin` instead of `plugins`.

For updates and Windows installation problems, see the [original instructions](https://github.com/obra/superpowers/blob/main/.opencode/INSTALL.md).

## Agents

Skip this section for the Model Router setup.

This copies the files in `agents/` into OpenCode's global agents folder. Files with the same name are **overwritten**. Run from the project root.

**PowerShell**

```powershell
New-Item -ItemType Directory -Force "$HOME/.config/opencode/agents" | Out-Null
Copy-Item agents/*.md "$HOME/.config/opencode/agents" -Force
```

**Bash**

```bash
mkdir -p "$HOME/.config/opencode/agents"
cp agents/*.md "$HOME/.config/opencode/agents/"
```

### Old agents

`flash-worker` is now called `worker`. Copying doesn't remove the old file. If `~/.config/opencode/agents/flash-worker.md` exists, ask the user whether to delete it. Delete it only if they agree.

Then [choose the models](#models).

## Models

The agent files don't set a model. You choose one for `worker` and one for the built-in `explore` agent in your global OpenCode config. Then set `general` to the same model as `worker`.

> [!IMPORTANT]
> **Agents:** ask the user which models to use. Don't choose for them.

1. Run `opencode models` to list the models available on this PC.
2. Read the global config, `~/.config/opencode/opencode.json` or `opencode.jsonc`, and note the current model of each of the two agents, if any.
3. Ask two separate questions: which model for `worker`, and which for `explore`. In each one:
   - If the agent already has a model, offer to keep it, as the first option.
   - If it has none, offer to skip. A skipped agent gets no model setting, so it uses the model of the session that calls it.
   - Offer the models from step 1, and let the user type another model ID. If that ID isn't in the list, warn them and ask them to confirm it.
4. Add each chosen model to the config. Edit the existing file, keeping its other settings and comments. If there's no config file, create `opencode.json`.
5. Set `general` to the model chosen for `worker`. If `worker` was skipped, skip `general` too.

Use the `agent` key. If the file already has an `agents` key, add the models there instead. Replace `<provider/model>` with the chosen IDs:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "agent": {
    "worker": {
      "model": "<provider/model>"
    },
    "general": {
      "model": "<same as worker>"
    },
    "explore": {
      "model": "<provider/model>"
    }
  }
}
```

A model's provider must be set up in your OpenCode config or signed in to.

## Model Router plugin

Instead of `orchestrator` and `worker`, the [OpenCode Model Router](https://github.com/marco-jardim/opencode-model-router) plugin chooses the model for each task. It generates the `@fast`, `@medium` and `@heavy` agents and routes work between them. This setup replaces both `orchestrator` and `worker`, so skip [Agents](#agents).

1. Add the plugin to the `plugins` array in your global OpenCode config, `~/.config/opencode/opencode.json` or `opencode.jsonc`, beside `superpowers`:

   ```json
   {
     "plugins": [
       "superpowers@git+https://github.com/obra/superpowers.git",
       "opencode-model-router"
     ]
   }
   ```

2. Set a mid-tier model as the default. Without it, builds run on the heavy tier.

   > [!WARNING]
   > **Don't spend your heavy model on ordinary work.** Set the mid-tier model as your default:
   >
   > ```json
   > {
   >   "model": "<your mid-tier model>",
   >   "autoshare": false
   > }
   > ```
   >
   > See the [recommended setup](https://github.com/marco-jardim/opencode-model-router#recommended-setup).

3. Pick a preset and write the agent settings:

   a. Ask the user which preset to use. The presets are `deepseek-flash-pro`, `glm-flash-deepseek-pro` and `glm-haiku-deepseek`. Recommend `deepseek-flash-pro` in the question.

   b. Back up `~/.config/opencode/opencode-model-router.overrides.jsonc` to `~/.config/opencode/opencode-model-router.overrides.jsonc.bak`. Skip this if the source does not exist.

   c. Copy `skills/routerai-monitor/opencode-model-router.overrides.jsonc` to `~/.config/opencode/opencode-model-router.overrides.jsonc`, then set `"activePreset"` to the chosen preset name.

   d. Edit `~/.config/opencode/opencode.jsonc`, keeping the existing settings and comments:
      - set the top-level `"model"` to the chosen preset's medium-tier model as `"routerai/<model>"`;
      - set `agent.explore.model` to the fast-tier model (the key is `explore`);
      - set `agent.general.model` to the medium-tier model.

      Remove only agent entries for old orchestrator + worker agents if they conflict, and tell the user which ones you removed.

4. Restart OpenCode, then check that the plugin is loaded:

   ```bash
   opencode plugin list
   ```
