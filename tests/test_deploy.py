"""Phase 008: the optional mirrors (deploy/<host>/), checked offline.

No account, network or CLI is needed: configs are parsed, workflows are read as data, and the host
scripts run with DRY_RUN=1, which prints the CLI command instead of running it (deploy/lib.sh).
"""

import json
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
DEPLOY = ROOT / "deploy"
WORKFLOWS = ROOT / ".github" / "workflows"
HOSTS = ("vercel", "netlify", "cloudflare")
CLIS = {"vercel": "vercel", "netlify": "netlify-cli", "cloudflare": "wrangler"}
SECRETS = {
    "vercel": ("VERCEL_TOKEN", "VERCEL_ORG_ID", "VERCEL_PROJECT_ID"),
    "netlify": ("NETLIFY_AUTH_TOKEN", "NETLIFY_SITE_ID"),
    "cloudflare": ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"),
}
TOKEN = "tok-SECRET-123"  # noqa: S105 (a fake token: it must never appear in printed commands)
EXPECTED_HEADERS = {  # decision D-36: the same set on every host
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "frame-ancestors 'none'",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def settings(host: str) -> dict[str, str]:
    values = {}
    for raw in (DEPLOY / host / "settings.env").read_text().splitlines():
        line = re.sub(r"\s+#.*$", "", raw).strip()
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            values[key] = value
    return values


def parse_headers_file(path: Path) -> dict[str, str]:
    lines = path.read_text().splitlines()
    assert lines[0] == "/*", f"{path}: one rule for every path"
    return dict(line.strip().split(": ", 1) for line in lines[1:] if line.strip())


def jsonc(path: Path) -> dict[str, object]:
    text = re.sub(r"^\s*//.*$", "", path.read_text(), flags=re.M)
    data: dict[str, object] = json.loads(text)
    return data


def workflow(name: str) -> dict[str, object]:
    data: dict[object, object] = yaml.safe_load((WORKFLOWS / name).read_text())
    data["on"] = data.pop(True, data.get("on"))  # YAML 1.1 reads the key `on` as True
    return {str(k): v for k, v in data.items()}


# ---------------------------------------------------------------- host configs


def test_every_host_sets_the_same_headers() -> None:
    vercel_routes = json.loads((DEPLOY / "vercel" / "config.json").read_text())["routes"]
    vercel_json = json.loads((DEPLOY / "vercel" / "vercel.json").read_text())
    static_headers = {h["key"]: h["value"] for h in vercel_json["headers"][0]["headers"]}
    assert vercel_json["headers"][0]["source"] == "/(.*)"
    assert vercel_routes[0]["headers"] == EXPECTED_HEADERS
    assert static_headers == EXPECTED_HEADERS
    assert parse_headers_file(DEPLOY / "netlify" / "_headers") == EXPECTED_HEADERS
    assert parse_headers_file(DEPLOY / "cloudflare" / "_headers") == EXPECTED_HEADERS


def test_vercel_routes_are_headers_then_files_then_404() -> None:
    config = json.loads((DEPLOY / "vercel" / "config.json").read_text())
    assert config["version"] == 3
    headers, files, missing = config["routes"]
    assert headers["src"] == "/(.*)" and headers["continue"] is True
    assert files == {"handle": "filesystem"}
    assert missing == {"src": "/(.*)", "status": 404, "dest": "/404.html"}


def test_vercel_fallback_runs_no_build() -> None:
    config = json.loads((DEPLOY / "vercel" / "vercel.json").read_text())
    assert config["framework"] is None
    assert config["buildCommand"] == config["installCommand"] == ""
    assert config["trailingSlash"] is True


def test_cloudflare_is_an_assets_only_worker_named_as_in_settings() -> None:
    config = jsonc(DEPLOY / "cloudflare" / "wrangler.jsonc")
    assert "main" not in config, "a script would make requests count against the Worker limits"
    assert config["name"] == settings("cloudflare")["CF_WORKER_NAME"]
    assets = config["assets"]
    assert isinstance(assets, dict)
    staged = (DEPLOY / "cloudflare" / str(assets["directory"])).resolve()
    assert staged == ROOT / ".deploy" / "cloudflare"
    assert assets["not_found_handling"] == "404-page"
    assert assets["html_handling"] == "auto-trailing-slash"


# ---------------------------------------------------------------- config layers (D-37)


@pytest.mark.parametrize("host", HOSTS)
def test_settings_are_plain_values_and_never_secrets(host: str) -> None:
    for raw in (DEPLOY / host / "settings.env").read_text().splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            assert re.match(r"^[A-Z][A-Z0-9_]*=", line), line
            assert "TOKEN" not in line.split("=")[0], "secrets belong in .env or GitHub"


@pytest.mark.parametrize("host", HOSTS)
def test_env_examples_hold_names_only(host: str) -> None:
    names = []
    for raw in (DEPLOY / host / ".env.example").read_text().splitlines():
        line = raw.strip().removeprefix("# ")
        if re.match(r"^[A-Z][A-Z0-9_]*=", line):
            key, _, value = line.partition("=")
            assert value == "", f"{host}/.env.example: {key} has a value"
            names.append(key)
    assert set(names) == set(SECRETS[host])


def test_gitignore_keeps_secrets_and_staging_out_of_git() -> None:
    ignored = (ROOT / ".gitignore").read_text().splitlines()
    for pattern in (".deploy/", "deploy/*/.env", "deploy/*/node_modules/", ".vercel/", ".netlify/"):
        assert pattern in ignored


def test_load_config_order_and_no_code_runs(tmp_path: Path) -> None:
    (tmp_path / "settings.env").write_text(
        "A=from-settings   # a comment\nB=from-settings\nC=from-settings\nX=$(touch pwned)\n"
    )
    (tmp_path / ".env").write_text('B="from-dotenv"\nC=from-dotenv\n')
    script = f'. {DEPLOY}/lib.sh; load_config_dir "$1"; printf "%s|%s|%s|%s" "$A" "$B" "$C" "$X"'
    env = {**os.environ, "C": "from-env"}
    for key in ("A", "B", "X"):
        env.pop(key, None)
    out = subprocess.run(
        ["bash", "-c", script, "_", str(tmp_path)],
        capture_output=True,
        text=True,
        check=True,
        cwd=tmp_path,
        env=env,
    ).stdout
    assert out == "from-settings|from-dotenv|from-env|$(touch pwned)"
    assert not (tmp_path / "pwned").exists()


def test_slug_makes_branch_names_url_safe() -> None:
    branch = "prjcard-AI_rag/Feature--X" + "y" * 40  # longer than 37 characters: cut
    out = subprocess.run(
        ["bash", "-c", f'. {DEPLOY}/lib.sh; slug "$1"', "_", branch],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,35}[a-z0-9])?", out)
    assert out.startswith("prjcard-ai-rag-feature-x")


# ---------------------------------------------------------------- pinned CLIs (D-35)


@pytest.mark.parametrize("host", HOSTS)
def test_cli_pinned_exactly_with_a_lockfile_without_registry_urls(host: str) -> None:
    package = json.loads((DEPLOY / host / "package.json").read_text())
    deps = package["devDependencies"]
    assert list(deps) == [CLIS[host]]
    assert re.fullmatch(r"\d+\.\d+\.\d+", deps[CLIS[host]]), "exact version, no ^ or ~"
    lock = (DEPLOY / host / "package-lock.json").read_text()
    assert json.loads(lock)["packages"][""]["devDependencies"] == deps
    assert '"resolved"' not in lock, "the lockfile must not name a registry (public repo)"
    assert "omit-lockfile-registry-resolved=true" in (DEPLOY / host / ".npmrc").read_text()


# ---------------------------------------------------------------- workflows (D-33, D-34)


@pytest.mark.parametrize("host", HOSTS)
def test_deploy_workflow_shape(host: str) -> None:
    wf = workflow(f"deploy-{host}.yml")
    on = wf["on"]
    assert isinstance(on, dict) and list(on) == ["workflow_dispatch"]
    inputs = on["workflow_dispatch"]["inputs"]
    assert inputs["branch"]["default"] == "main"
    assert inputs["target"]["options"] == ["preview", "production"]
    assert inputs["target"]["default"] == "preview"
    assert wf["permissions"] == {"contents": "read"}
    assert wf["concurrency"] == {"group": f"deploy-{host}", "cancel-in-progress": False}
    jobs = wf["jobs"]
    assert isinstance(jobs, dict)
    assert jobs["build"]["uses"] == "./.github/workflows/build-site.yml"
    assert "secrets" not in jobs["build"], "the build runs branch code: no secrets"
    deploy = jobs["deploy"]
    assert deploy["environment"]["name"] == host
    checkout = deploy["steps"][0]
    assert checkout["uses"].startswith("actions/checkout@")
    assert "ref" not in checkout.get("with", {}), "deploy scripts come from the workflow's commit"


@pytest.mark.parametrize("host", HOSTS)
def test_deploy_workflow_guards_production_before_building(host: str) -> None:
    guard = workflow(f"deploy-{host}.yml")["jobs"]["guard"]  # type: ignore[index]
    script = guard["steps"][0]["run"]
    assert '"$TARGET" = production' in script and '"$BRANCH" != main' in script
    assert "${{" not in script, "inputs reach the script through env:, never pasted in"


@pytest.mark.parametrize("host", HOSTS)
def test_deploy_workflow_sees_only_its_own_secrets(host: str) -> None:
    text = (WORKFLOWS / f"deploy-{host}.yml").read_text()
    for name in SECRETS[host]:
        assert name in text
    for other in HOSTS:
        if other != host:
            for name in SECRETS[other]:
                assert name not in text, f"deploy-{host}.yml mentions {name}"


def test_build_site_is_reusable_and_secret_free() -> None:
    wf = workflow("build-site.yml")
    text = (WORKFLOWS / "build-site.yml").read_text()
    assert list(wf["on"]) == ["workflow_call"]  # type: ignore[arg-type]
    assert "secrets." not in text
    build = wf["jobs"]["build"]  # type: ignore[index]
    assert build["env"]["PORTFOLIO_PDF"] == "required"
    assert any(step.get("run") == "make check" for step in build["steps"])


@pytest.mark.parametrize("name", ["build-site.yml", *(f"deploy-{h}.yml" for h in HOSTS)])
def test_actions_pinned_by_sha(name: str) -> None:
    for ref in re.findall(r"uses:\s*([^\s#]+)", (WORKFLOWS / name).read_text()):
        if not ref.startswith("./"):
            assert re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}", ref), ref


# ---------------------------------------------------------------- the host scripts (DRY_RUN)


@pytest.fixture
def site(tmp_path: Path) -> Path:
    built = tmp_path / "site"
    (built / "cv").mkdir(parents=True)
    (built / "index.html").write_text("<title>A Coder's CV</title>")
    (built / "404.html").write_text("home page")
    (built / "cv" / "Someone-CV.pdf").write_bytes(b"%PDF-")
    return built


def run(host: str, *args: str, tmp: Path, **env: str) -> subprocess.CompletedProcess[str]:
    prefixes = ("VERCEL", "NETLIFY", "CF_", "CLOUD")
    base = {k: v for k, v in os.environ.items() if not k.startswith(prefixes)}
    base |= {
        "DRY_RUN": "1",
        "GITHUB_ACTIONS": "true",  # skip the laptop-only git checks
        "DEPLOY_BRANCH": "feature/x",
        "DEPLOY_SHA": "0123456789abcdef",
        "DEPLOY_STAGE_ROOT": str(tmp / "stage"),
        "DEPLOY_NO_DOTENV": "1",
        "HOME": str(tmp),  # no CLI logins
        "VERCEL_ORG_ID": "org",
        "VERCEL_PROJECT_ID": "prj",
        "VERCEL_TOKEN": TOKEN,
        "NETLIFY_SITE_ID": "site-id",
        "NETLIFY_AUTH_TOKEN": TOKEN,
        "CLOUDFLARE_ACCOUNT_ID": "acct",
        "CLOUDFLARE_API_TOKEN": TOKEN,
    }
    base.pop("GITHUB_OUTPUT", None)
    base.pop("GITHUB_STEP_SUMMARY", None)
    return subprocess.run(
        [str(DEPLOY / host / "deploy.sh"), *args],
        capture_output=True,
        text=True,
        env=base | env,
        check=False,
    )


@pytest.mark.parametrize("host", HOSTS)
def test_production_is_refused_off_main(host: str, site: Path, tmp_path: Path) -> None:
    result = run(host, "production", str(site), tmp=tmp_path)
    assert result.returncode != 0
    assert "production deploys only from main" in result.stderr
    assert "DRY_RUN" not in result.stdout


@pytest.mark.parametrize(
    ("host", "env", "preview_has", "production_has"),
    [
        ("vercel", {}, ["deploy", "--prebuilt"], ["--prebuilt", "--prod"]),
        ("vercel", {"VERCEL_MODE": "static"}, ["deploy", "--yes"], ["--prod"]),
        ("netlify", {}, ["--no-build", "--alias", "feature-x"], ["--no-build", "--prod"]),
        ("netlify", {"NETLIFY_PREVIEW_ALIAS": "off"}, ["--no-build"], ["--prod"]),
        ("cloudflare", {}, ["versions", "upload", "--preview-alias", "feature-x"], ["deploy"]),
        ("cloudflare", {"CF_PREVIEW_MODE": "version"}, ["versions", "upload"], ["deploy"]),
    ],
)
def test_commands_per_target_and_switch(  # noqa: PLR0917 (parametrized)
    host: str,
    env: dict[str, str],
    preview_has: list[str],
    production_has: list[str],
    site: Path,
    tmp_path: Path,
) -> None:
    preview = run(host, "preview", str(site), tmp=tmp_path, **env)
    production = run(host, "production", str(site), tmp=tmp_path, DEPLOY_BRANCH="main", **env)
    for result, wanted in ((preview, preview_has), (production, production_has)):
        assert result.returncode == 0, result.stderr
        words = result.stdout.removeprefix("DRY_RUN: ").split()
        for word in wanted:
            assert word in words, (word, result.stdout)
        assert TOKEN not in result.stdout + result.stderr
    assert "--prod" not in preview.stdout.split()
    if host == "vercel" and env.get("VERCEL_MODE") == "static":
        assert "--prebuilt" not in preview.stdout.split()
    if env.get("NETLIFY_PREVIEW_ALIAS") == "off" or env.get("CF_PREVIEW_MODE") == "version":
        assert "alias" not in preview.stdout
    if host == "cloudflare":
        assert "versions" not in production.stdout.split()


def test_vercel_token_is_masked(site: Path, tmp_path: Path) -> None:
    result = run("vercel", "preview", str(site), tmp=tmp_path)
    assert "--token '***'" in result.stdout or "--token \\*\\*\\*" in result.stdout


@pytest.mark.parametrize(
    ("host", "var", "bad"),
    [
        ("vercel", "VERCEL_MODE", "edge"),
        ("netlify", "NETLIFY_PREVIEW_ALIAS", "yes"),
        ("cloudflare", "CF_PREVIEW_MODE", "branch"),
    ],
)
def test_unknown_switch_value_is_refused(
    host: str, var: str, bad: str, site: Path, tmp_path: Path
) -> None:
    result = run(host, "preview", str(site), tmp=tmp_path, **{var: bad})
    assert result.returncode == 2
    assert "allowed:" in result.stderr


@pytest.mark.parametrize("host", HOSTS)
def test_missing_ids_are_named(host: str, site: Path, tmp_path: Path) -> None:
    blank = dict.fromkeys(SECRETS[host], "")
    result = run(host, "preview", str(site), tmp=tmp_path, **blank)
    assert result.returncode == 2
    assert "missing:" in result.stderr


def test_preview_refuses_an_incomplete_build(tmp_path: Path) -> None:
    empty = tmp_path / "site"
    empty.mkdir()
    result = run("cloudflare", "preview", str(empty), tmp=tmp_path)
    assert result.returncode != 0
    assert "deploy-build" in result.stderr


def test_staging_layouts(site: Path, tmp_path: Path) -> None:
    run("vercel", "preview", str(site), tmp=tmp_path)
    output = tmp_path / "stage" / "vercel" / ".vercel" / "output"
    assert (output / "config.json").is_file() and (output / "static" / "index.html").is_file()
    run("vercel", "preview", str(site), tmp=tmp_path, VERCEL_MODE="static")
    assert (tmp_path / "stage" / "vercel" / "vercel.json").is_file()
    for host in ("netlify", "cloudflare"):
        run(host, "preview", str(site), tmp=tmp_path)
        assert (tmp_path / "stage" / host / "_headers").is_file()
        assert (tmp_path / "stage" / host / "cv" / "Someone-CV.pdf").is_file()
    assert (site / "index.html").is_file() and not (site / "_headers").exists(), "site/ untouched"


@pytest.mark.parametrize(("host", "words"), [("cloudflare", ["dev", "--ip", "127.0.0.1"])])
def test_local_emulator_binds_to_loopback(
    host: str, words: list[str], site: Path, tmp_path: Path
) -> None:
    result = run(host, "local", str(site), tmp=tmp_path)
    assert result.returncode == 0, result.stderr
    for word in words:
        assert word in result.stdout.split()


def test_netlify_local_is_offline(site: Path, tmp_path: Path) -> None:
    result = run("netlify", "local", str(site), tmp=tmp_path)
    assert result.returncode == 0, result.stderr
    assert {"dev", "--offline"} <= set(result.stdout.split())


def test_vercel_local_only_stages(site: Path, tmp_path: Path) -> None:
    result = run("vercel", "local", str(site), tmp=tmp_path)
    assert result.returncode == 0
    assert "no local emulator" in result.stderr


@pytest.mark.parametrize("host", HOSTS)
def test_doctor_names_every_missing_item(host: str, site: Path, tmp_path: Path) -> None:
    blank = dict.fromkeys(SECRETS[host], "")
    result = run(host, "doctor", str(site), tmp=tmp_path, **blank)
    assert result.returncode == 1
    failures = [line for line in result.stdout.splitlines() if "✗" in line]
    assert failures and all("->" in line for line in failures)
    assert any("login" in line for line in failures)


@pytest.mark.parametrize("host", HOSTS)
def test_doctor_accepts_filled_values(host: str, site: Path, tmp_path: Path) -> None:
    result = run(host, "doctor", str(site), tmp=tmp_path, CF_SUBDOMAIN="someone")
    for name in SECRETS[host]:
        assert f"✓ {name} is set" in result.stdout
    assert TOKEN not in result.stdout


# ---------------------------------------------------------------- URL parsing


def lib(func: str, *args: str) -> str:
    script = f'. {DEPLOY}/lib.sh; {func} "$@"'
    return subprocess.run(
        ["bash", "-c", script, "_", *args], capture_output=True, text=True, check=True
    ).stdout.strip()


@pytest.mark.parametrize(
    ("payload", "keys", "url"),
    [
        (
            '{"deploy_url": "https://a--s.netlify.app", "url": "https://s.netlify.app"}',
            "deploy_url url",
            "https://a--s.netlify.app",
        ),
        (
            '{"deploy_url": "https://a--s.netlify.app", "url": "https://s.netlify.app"}',
            "url deploy_url",
            "https://s.netlify.app",
        ),
        (
            'noise before\n{"url": "https://s.netlify.app"}',
            "deploy_url url",
            "https://s.netlify.app",
        ),
    ],
)
def test_url_from_json(payload: str, keys: str, url: str, tmp_path: Path) -> None:
    out = tmp_path / "out"
    out.write_text(payload)
    assert lib("url_from_json", str(out), *keys.split()) == url


def test_last_https_url_skips_colours_and_other_hosts(tmp_path: Path) -> None:
    out = tmp_path / "out"
    out.write_text(
        "Uploaded cv (1.2 sec)\n\x1b[32mVersion Preview URL:\x1b[0m https://abc-cv.someone.workers.dev\n"
        "Docs: https://developers.cloudflare.com/workers/\n"
    )
    assert lib("last_https_url", str(out), r"workers\.dev") == "https://abc-cv.someone.workers.dev"


@pytest.mark.parametrize("script", ["lib.sh", "smoke.sh", *(f"{h}/deploy.sh" for h in HOSTS)])
def test_scripts_parse(script: str) -> None:
    subprocess.run(["bash", "-n", str(DEPLOY / script)], check=True)
