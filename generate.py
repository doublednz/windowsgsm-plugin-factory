#!/usr/bin/env python3
"""
WindowsGSM plugin factory.

Usage:
    python3 generate.py games/palworld.yaml
    python3 generate.py games/valheim.yaml
    python3 generate.py --all          # regenerate every game in games/

Reads a per-game YAML config, renders it against template/Plugin.cs.j2 (+ README/LICENSE/.gitignore
templates), and writes a ready-to-push repo folder to output/WindowsGSM.<ClassName>/, following the
same structure GitHub's "generated from ohmcodes/WindowsGSM.PluginTemplate" plugins use:

    WindowsGSM.<Game>/
        <Game>.cs/<Game>.cs
        README.md
        LICENSE
        .gitignore

After generation:
    cd output/WindowsGSM.<Game>
    git init && git add . && git commit -m "Initial commit"
    gh repo create WindowsGSM.<Game> --public --source=. --push
    (or create the repo on github.com first, then git remote add + push)
"""
import argparse
import datetime
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).parent
TEMPLATE_DIR = ROOT / "template"
GAMES_DIR = ROOT / "games"
OUTPUT_DIR = ROOT / "output"

FACTORY_REPO_NAME = "windowsgsm-plugin-factory"
FACTORY_REPO_URL = "https://github.com/doubledNZ/windowsgsm-plugin-factory"

QUERY_METHOD_MAP = {
    "A2S": "new A2S()",
    "FIVEM": "new FIVEM()",
    "UT3": "new UT3()",
    None: "null",
    "null": "null",
}

# Placeholders authors can use in start_params -> real C# expressions on _serverData
PARAM_PLACEHOLDERS = {
    "ServerIP": "_serverData.ServerIP",
    "ServerPort": "_serverData.ServerPort",
    "ServerQueryPort": "_serverData.ServerQueryPort",
    "ServerMaxPlayer": "_serverData.ServerMaxPlayer",
    "ServerName": "_serverData.ServerName",
}


def build_param_lines(start_params):
    """
    Each entry in start_params is written in YAML using plain, human-readable quotes,
    e.g.  -servername="{ServerName}"
    Since this ends up inside a C# interpolated string (`$"..."`), any literal `"` in the
    YAML value has to become `\"` - otherwise it terminates the C# string early and produces
    invalid code (this is exactly the bug that showed up in the first generator test run).
    """
    lines = []
    for raw in start_params:
        expr = raw
        for key, csharp in PARAM_PLACEHOLDERS.items():
            expr = expr.replace("{" + key + "}", "{" + csharp + "}")
        expr = expr.replace('"', '\\"')
        lines.append(f'param += $"{expr} ";')
    return lines


def load_config(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    required = ["class_name", "full_name", "author", "description", "version",
                "repo_url", "color", "app_id", "start_path", "start_params"]
    missing = [k for k in required if k not in cfg]
    if missing:
        raise ValueError(f"{path.name}: missing required fields: {', '.join(missing)}")

    cfg.setdefault("login_anonymous", True)
    cfg.setdefault("allows_embed_console", True)
    cfg.setdefault("port_increments", 1)
    cfg.setdefault("query_method", None)
    cfg.setdefault("stop_method", "ctrl_c")
    cfg.setdefault("auto_config_copy", None)
    cfg.setdefault("steamdb_url", None)
    cfg.setdefault("docs", None)
    cfg.setdefault("notes", None)
    cfg.setdefault("derived_from", None)

    defaults = cfg.get("defaults", {})
    for key in ["server_name", "map", "max_players", "port", "query_port", "additional"]:
        defaults.setdefault(key, "")
    cfg["defaults"] = defaults

    return cfg


def render_game(cfg: dict, env: Environment) -> Path:
    class_name = cfg["class_name"]
    out_dir = OUTPUT_DIR / f"WindowsGSM.{class_name}"
    cs_dir = out_dir / f"{class_name}.cs"
    cs_dir.mkdir(parents=True, exist_ok=True)

    context = dict(cfg)
    context["query_method_expr"] = QUERY_METHOD_MAP.get(cfg["query_method"], "null")
    context["start_param_lines"] = build_param_lines(cfg["start_params"])
    context["year"] = datetime.date.today().year
    context["factory_repo_name"] = FACTORY_REPO_NAME
    context["factory_repo_url"] = FACTORY_REPO_URL

    # .cs file
    cs_template = env.get_template("Plugin.cs.j2")
    (cs_dir / f"{class_name}.cs").write_text(cs_template.render(**context), encoding="utf-8-sig")

    # README.md
    readme_template = env.get_template("README.md.j2")
    (out_dir / "README.md").write_text(readme_template.render(**context), encoding="utf-8")

    # LICENSE
    license_template = env.get_template("LICENSE.j2")
    (out_dir / "LICENSE").write_text(license_template.render(**context), encoding="utf-8")

    # .gitignore (static, just copy)
    (out_dir / ".gitignore").write_text(
        (TEMPLATE_DIR / "gitignore").read_text(encoding="utf-8"), encoding="utf-8"
    )

    return out_dir


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config", nargs="?", help="Path to a games/*.yaml file")
    parser.add_argument("--all", action="store_true", help="Generate every game in games/")
    args = parser.parse_args()

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )

    if args.all:
        configs = sorted(GAMES_DIR.glob("*.yaml"))
    elif args.config:
        configs = [Path(args.config)]
    else:
        parser.print_help()
        sys.exit(1)

    for path in configs:
        cfg = load_config(path)
        out_dir = render_game(cfg, env)
        print(f"✔ {path.name} -> {out_dir.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
