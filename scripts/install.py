"""Install native Orchestrate skills, models, and roles for the selected clients."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CLAUDE = ROOT / ".claude"
CODEX_SKILL = ROOT / ".agents/skills/orchestrate"
CODEX_ROLES = ROOT / ".codex/agents"
CLIENTS = ("claude", "codex")


def client_links(client, home, environ):
    if client == "claude":
        destination = Path(environ.get("CLAUDE_CONFIG_DIR") or home / ".claude").expanduser()
        skill = CLAUDE / "skills/orchestrate"
        config = CLAUDE / "orchestration.json"
        links = {destination / "skills/orchestrate": skill,
                 destination / config.name: config}
        agents = (CLAUDE / "agents").glob("orch*.md")
    else:
        destination = Path(environ.get("CODEX_HOME") or home / ".codex").expanduser()
        links = {home / ".agents/skills/orchestrate": CODEX_SKILL}
        names = ("worker", "executor", "reviewer", "worker-retry", "executor-retry")
        agents = [CODEX_ROLES / f"orch-{name}.toml" for name in names]
    for agent in sorted(agents):
        links[destination / "agents" / agent.name] = agent
    return links


def selected_clients(target):
    if target == "both":
        return CLIENTS
    if target != "auto":
        return [target]
    installed = [name for name in CLIENTS if shutil.which(name)]
    if not installed:
        raise ValueError("No client on PATH. Choose ./install.sh claude, codex, or both.")
    return installed


def profile_settings(client, profile):
    if client == "claude":
        config = CLAUDE / "orchestration.json"
        script = CLAUDE / "skills/orchestrate/scripts/sync_models.py"
        command = [sys.executable, script]
        if profile:
            command += ["--profile", profile]
        check = [sys.executable, script, "--check"]
    else:
        config = CODEX_SKILL / "orchestration.json"
        script = CODEX_SKILL / "scripts/orchestration.py"
        command = [sys.executable, script]
        command += ["profile", profile] if profile else ["sync"]
        check = [sys.executable, script, "check"]
    settings = json.loads(config.read_text(encoding="utf-8"))
    if not isinstance(settings, dict) or not isinstance(settings.get("profiles", {}), dict):
        raise ValueError(f"Invalid profile configuration in {config}")
    if profile and profile != "default" and profile not in settings.get("profiles", {}):
        raise ValueError(f"Unknown {client} profile: {profile}")
    return config, command, check


def link_file(target, source):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink():
        with TemporaryDirectory(dir=target.parent) as temp:
            link = Path(temp) / "link"
            link.symlink_to(source, target_is_directory=source.is_dir())
            link.replace(target)
    else:
        target.symlink_to(source, target_is_directory=source.is_dir())


def install(clients, profile, replace_links, home, environ):
    settings = [profile_settings(client, profile) for client in clients]
    links = {}
    for client in clients:
        links.update(client_links(client, home, environ))
    changes = {}
    for target, source in links.items():
        if target.is_symlink():
            if target.resolve() == source:
                continue
            if not replace_links:
                raise ValueError(f"Existing link at {target}. Use --replace-links to migrate it.")
        elif target.exists():
            raise ValueError(f"Existing file or directory at {target}. Move it aside first.")
        changes[target] = source

    # Save exactly the source files the two generators can change.
    managed = [config for config, _, _ in settings]
    managed.extend(source for source in links.values() if source.suffix in (".toml", ".md"))
    if "claude" in clients:
        managed.append(CLAUDE / "skills/orchestrate/SKILL.md")
    originals = {path: path.read_bytes() if path.exists() else None for path in managed}
    installed = {}
    try:
        for _, command, check in settings:
            for args in (command, check):
                result = subprocess.run(args, cwd=ROOT, stdout=subprocess.PIPE, text=True)
                if result.returncode:
                    print(result.stdout, file=sys.stderr, end="")
                    result.check_returncode()
        for target, source in changes.items():
            previous = target.readlink() if target.is_symlink() else None
            link_file(target, source)
            installed[target] = previous
    except (OSError, subprocess.CalledProcessError, KeyboardInterrupt):
        for target, previous in reversed(installed.items()):
            if previous is None:
                target.unlink()
            else:
                link_file(target, previous)
        for path, contents in originals.items():
            if contents is None:
                path.unlink(missing_ok=True)
            elif not path.exists() or path.read_bytes() != contents:
                path.write_bytes(contents)
        raise
    for client, (config, _, _) in zip(clients, settings):
        active = json.loads(config.read_text(encoding="utf-8")).get("profile", "default")
        print(f"{client} installed (profile={active})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default="auto", choices=("auto", *CLIENTS, "both"))
    parser.add_argument("--profile", help="Activate this profile in each selected client")
    parser.add_argument("--replace-links", action="store_true",
                        help="Repoint existing Orchestrate symlinks to this checkout")
    argv = ["--" + arg if arg.startswith("profile=") else arg for arg in sys.argv[1:]]
    args = parser.parse_args(argv)
    if args.profile == "":
        parser.error("A profile name is required")
    try:
        install(selected_clients(args.target), args.profile, args.replace_links, Path.home(), os.environ)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Install failed: {error}\n")


if __name__ == "__main__":
    main()
