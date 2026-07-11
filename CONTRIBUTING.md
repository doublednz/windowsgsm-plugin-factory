# Contributing a new game

Adding support for a new Steam dedicated server is just a new YAML file in `games/`. You don't
need to touch the template or the generator.

## Steps

1. Copy `games/valheim.yaml` as a starting point.
2. Fill in every field — see the comments in that file and the "Writing a new game config"
   section of the main README for what each one means.
3. Run it locally and read the output before opening a PR:
   ```bash
   pip install -r requirements.txt
   python3 generate.py games/yourgame.yaml
   cat output/WindowsGSM.YourGame/YourGame.cs/YourGame.cs
   ```
4. Open a PR with just the new `games/yourgame.yaml` file.

## Before you submit, verify against the game's actual current docs

This is the part that matters most — a wrong AppID or launch flag produces a plugin that looks
fine, generates without errors, and then silently fails to start someone's server. Check:

- [ ] **AppID** is the *dedicated server's* AppID from [SteamDB](https://steamdb.info/), not the
      base game's AppID (these are often different — e.g. Palworld the game is `1623730`, its
      dedicated server is `2394010`)
- [ ] **`start_path`** matches the actual relative path to the server executable after a fresh
      `steamcmd +app_update <appid>` install — test this yourself if you can, don't guess from a
      blog post
- [ ] **`start_params`** match launch flags confirmed in the game's own official dedicated-server
      documentation (not a 2+ year old forum post — server binaries change launch args between
      major updates)
- [ ] **`stop_method`** — confirm whether the server actually shuts down cleanly on Ctrl+C
      (`ctrl_c`) or needs to be hard-killed (`kill`); an incorrect `ctrl_c` on a server that
      ignores it can corrupt in-progress saves
- [ ] If you're adapting an existing MIT-licensed plugin (from ohmcodes or anyone else) rather
      than writing the config fresh from official docs, fill in `derived_from:` so the generated
      LICENSE keeps their copyright notice, as MIT requires
- [ ] Set `notes:` honestly — if you haven't tested against a live server, say so, the way
      `games/valheim.yaml` does. A config marked "unverified" that turns out fine is a minor
      inconvenience for the next person; a config marked as verified that isn't wastes someone's
      afternoon debugging a server that won't boot.

## CI

Every PR runs `generate.py --all` and checks the output for leftover template tags and unbalanced
braces. That catches broken YAML or a template bug — it does **not** catch a wrong AppID or a
launch flag that's since changed, since the generator has no way to know that. Human verification
against current docs is still on you.

## What this repo does not cover

Games that don't use WindowsGSM's `SteamCMDAgent` (no SteamCMD listing, or config-file-only
servers with no meaningful command-line launch params) need a different code shape than
`template/Plugin.cs.j2` provides. Open an issue if you want to help build that variant rather than
forcing a square peg into this template.
