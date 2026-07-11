# windowsgsm-plugin-factory

A small generator for [WindowsGSM](https://windowsgsm.com/) plugins. WindowsGSM's plugin system
expects **one GitHub repo per game** (`WindowsGSM.<Game>`, generated from ohmcodes'
[WindowsGSM.PluginTemplate](https://github.com/ohmcodes/WindowsGSM.PluginTemplate) convention),
which is how the community ends up with dozens of nearly-identical `.cs` files that all drift
independently once their original author moves on. This tool keeps that per-repo structure (so
existing WindowsGSM installs/marketplace behavior isn't disrupted) but generates each plugin from
one shared template, so a fix or convention change can be applied to every game at once instead of
by hand, repo by repo.

Add a new game = write a ~30-line YAML file. Existing games get regenerated automatically if you
change the shared template. See [CONTRIBUTING.md](CONTRIBUTING.md) if you want to submit one.

[![Validate plugin configs](https://github.com/doubledNZ/windowsgsm-plugin-factory/actions/workflows/validate.yml/badge.svg)](https://github.com/doubledNZ/windowsgsm-plugin-factory/actions/workflows/validate.yml)

## Layout
```
template/
  Plugin.cs.j2      the actual plugin source, parameterized
  README.md.j2       generated per-repo README
  LICENSE.j2         MIT license, with dual-copyright support for derivative plugins
  gitignore          static, copied as-is
games/
  palworld.yaml      example: derived from an existing MIT-licensed plugin
  valheim.yaml        example: written fresh from public docs (marked unverified - see its notes)
generate.py           the generator
.github/workflows/    CI: regenerates every config on every push/PR, fails on template bugs
output/               generated repos land here (gitignored, not checked in)
```

## Usage
```bash
pip install -r requirements.txt

python3 generate.py games/palworld.yaml    # generate one game
python3 generate.py --all                  # regenerate every game in games/
```

Each run produces `output/WindowsGSM.<Game>/` containing `<Game>.cs/<Game>.cs`, `README.md`,
`LICENSE`, and `.gitignore` — ready to become its own repo:

```bash
cd output/WindowsGSM.Palworld
git init && git add . && git commit -m "Initial commit"
gh repo create WindowsGSM.Palworld --public --source=. --push
# (or create the empty repo on github.com first, then `git remote add origin ...` + `git push`)
```

## Writing a new game config
Copy `games/valheim.yaml` as a starting point (it has no dependency on any existing plugin) and
fill in:

- `app_id` — the **dedicated server** AppID from SteamDB, not the game's own AppID (they're
  sometimes different — Palworld's game is `1623730`, its dedicated server is `2394010`)
- `start_path` — relative path to the server executable after SteamCMD installs it
- `start_params` — the launch flags WindowsGSM should pass in. Available placeholders:
  `{ServerIP}` `{ServerPort}` `{ServerQueryPort}` `{ServerMaxPlayer}` `{ServerName}`
- `stop_method` — `ctrl_c` (send Ctrl+C to the console, works for most Unreal/Unity servers) or
  `kill` (hard-kill the process, for servers that don't shut down cleanly on Ctrl+C)
- `auto_config_copy` — set this if the game ships a `Default*.ini`/template config that admins are
  normally told to copy-and-rename by hand (like Palworld). Leave as `null` otherwise.

**Always verify AppID, exe path, and launch flags against the game's actual dedicated server
docs before publishing** — don't just guess from the game's Steam store page. See
[CONTRIBUTING.md](CONTRIBUTING.md) for the full pre-submission checklist.

## Licensing / attribution
- If a config's `derived_from:` block is set (see `palworld.yaml`), the generated LICENSE keeps
  the original author's copyright notice alongside yours, as MIT requires for a derivative work.
- If `derived_from:` is omitted, the plugin is treated as original work under your name only.
- Either way, set `author:` and `repo_url:` in each YAML to your own GitHub details before
  generating and publishing.
- The factory tool itself (this repo — the templates and `generate.py`) is MIT-licensed under
  doubledNZ, as original tooling, separate from whatever license each *generated* plugin ends up
  with.

## Known limitation
This only covers SteamCMD-based games using WindowsGSM's `SteamCMDAgent` base class, which is the
large majority of Steam dedicated servers. A handful of games (e.g. ones with no SteamCMD
listing, or config-file-only servers like Enshrouded) need a different base class and aren't
supported by this template yet — open an issue if you want to help build that variant.

