"""Resolve publication policy from GitHub metadata. Never execute a tag checkout."""
import json
import os
import re
import subprocess
from pathlib import Path

TAG = re.compile(r"orca-v([0-9]+\.[0-9]+\.[0-9]+-[0-9]+)")
REPO = "rino0601/orca-termux"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def validate(event, run, release, main, tag_sha, wanted, current, published):
    require(event in {"push", "workflow_dispatch", "workflow_run"}, "unexpected event")
    if event != "workflow_run":
        require(current == published, "stale or unrecognized public APT")
        return "restore"
    require(run["event"] == "release" and run["conclusion"] == "success"
            and run["path"] == ".github/workflows/release.yml"
            and run["head_repository"]["full_name"] == REPO, "invalid trigger")
    require(run["display_title"] == f"orca-release-{release['id']}"
            and release["published_at"] and not release["draft"]
            and not release["prerelease"], "not a published stable release")
    require(main == tag_sha == run["head_sha"], "tag must point to trusted main HEAD")
    require(release["tag_name"] == "orca-v" + wanted and TAG.fullmatch(release["tag_name"])
            and wanted == published, "release version mismatch")
    require(subprocess.run(["dpkg", "--compare-versions", wanted, "gt", current]).returncode == 0,
            "version must increase")
    return "sign"


def api(path, *args):
    return subprocess.check_output(["gh", "api", f"repos/{REPO}/{path}", *args], text=True)


def main():
    event = os.environ["GITHUB_EVENT_NAME"]
    require(os.environ["GITHUB_REF"] == "refs/heads/main" and os.environ["GITHUB_REPOSITORY"] == REPO,
            "main only")
    run = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()).get("workflow_run", {})
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    tags = api("releases", "--paginate", "--jq",
               ".[] | select(.draft == false and .prerelease == false) | .tag_name")
    versions = [m[1] for tag in tags.splitlines() if (m := TAG.fullmatch(tag))]
    published = max(["1.4.326-1", *versions], key=lambda v: tuple(map(int, re.split(r"[.-]", v))))
    release, sha = {}, None
    if event == "workflow_run":
        match = re.fullmatch(r"orca-release-([0-9]+)", run["display_title"])
        require(match, "invalid release id")
        release = json.loads(api("releases/" + match[1]))
        tag = release["tag_name"]
        require(TAG.fullmatch(tag), "invalid tag")
        sha = json.loads(api("commits/" + tag))["sha"]
    fields = dict(line.split("=", 1) for line in Path("packaging/release").read_text().splitlines())
    wanted = fields["VERSION"] + "-" + fields["REVISION"]
    index = Path("site/apt/dists/stable/main/binary-aarch64/Packages").read_text()
    current = re.search(r"^Version: (.+)$", index, re.M)[1]
    print(validate(event, run, release, head, sha, wanted, current, published))


if __name__ == "__main__":
    main()
