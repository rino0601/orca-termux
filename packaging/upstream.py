"""Check stable Orca releases and propose changes to the three version pins."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

SOURCE = "stablyai/orca"
REPO = "rino0601/orca-termux"
ASSET = "orca-server-linux-arm64.tar.gz"
VERSION = r"(?:0|[1-9][0-9]{0,8})(?:\.(?:0|[1-9][0-9]{0,8})){2}"
RELEASE = Path("packaging/release")
CONTROLS = [Path("packaging") / name / "control" for name in ("orca", "orca-github")]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def version_number(value):
    require(re.fullmatch(VERSION, value), "expected a numeric x.y.z version")
    return tuple(map(int, value.split(".")))


def github(path):
    return json.loads(subprocess.check_output(["gh", "api", "--hostname", "github.com", path]))


def metadata(tag):
    if tag:
        require(re.fullmatch("v" + VERSION, tag), "expected vX.Y.Z")
    suffix = "tags/" + tag if tag else "latest"
    data = github(f"repos/{SOURCE}/releases/{suffix}")
    version = data["tag_name"].removeprefix("v")
    version_number(version)
    expected = "v" + version
    base = f"https://github.com/{SOURCE}/releases"
    require(data["tag_name"] == expected and (not tag or tag == expected)
            and data["draft"] is False and data["prerelease"] is False and data["published_at"]
            and data["html_url"] == f"{base}/tag/{expected}", "unexpected release")
    assets = [a for a in data["assets"] if a["name"] == ASSET]
    require(len(assets) == 1, "expected exactly one Linux ARM64 archive")
    asset = assets[0]
    url = f"{base}/download/{expected}/{ASSET}"
    require(asset["state"] == "uploaded" and asset["browser_download_url"] == url
            and re.fullmatch("sha256:[a-f0-9]{64}", asset["digest"] or "")
            and 0 < asset["size"] <= 256 * 1024**2, "unexpected archive metadata")
    return version, asset["digest"][7:], url, asset["size"]


def changes(version, digest):
    current = RELEASE.read_text()
    match = re.fullmatch(rf"VERSION=({VERSION})\nREVISION=([1-9][0-9]*)\nSHA256=([a-f0-9]{{64}})\n", current)
    require(match and re.fullmatch("[a-f0-9]{64}", digest), "invalid pins")
    if version_number(version) <= version_number(match[1]):
        require(version != match[1] or digest == match[3], "digest changed for current version")
        return {}
    result = {RELEASE: f"VERSION={version}\nREVISION=1\nSHA256={digest}\n"}
    for path in CONTROLS:
        old = path.read_text()
        fields = re.findall("^Version: (.*)$", old, re.M)
        require(fields == [f"{match[1]}-{match[2]}"], f"version mismatch in {path}")
        result[path] = re.sub("^Version: .*$", f"Version: {version}-1", old, flags=re.M)
    return result


def inspect_archive(path, version, digest):
    with path.open("rb") as src:
        require(hashlib.file_digest(src, "sha256").hexdigest() == digest, "archive SHA256 mismatch")
    prefix = f"orca-server-{version}-linux-arm64"
    with tarfile.open(path, "r:gz") as tar:
        files = {}
        total = 0
        for item in tar:
            total += item.size
            require(total < 1024**3 and len(files) < 20000 and (item.isfile() or item.isdir())
                    and item.name.split("/")[0] == prefix and ".." not in item.name.split("/")
                    and item.name == str(Path(item.name)) and item.name not in files,
                    "unsafe or unexpected archive layout")
            files[item.name] = item

        def member(name):
            item = files[f"{prefix}/{name}"]
            require(item.isfile() and item.size > 0, f"missing {name}")
            return item

        def read(name):
            item = member(name)
            require(item.size < 1024, "invalid manifest size")
            return tar.extractfile(item).read().decode().strip()

        runtime = read("orcad/.runtime-node")
        require(re.fullmatch("[0-9a-f]{64}", runtime), "invalid Node identifier")
        manifest = read("VERSION").splitlines()
        require(len(manifest) == 4 and manifest[0] == "orca " + version
                and manifest[1] == "orcad " + read("orcad/.version")
                and re.fullmatch("node " + VERSION, manifest[2])
                and manifest[3] == "target linux-arm64-glibc"
                and read("orcad/.server-target") == "linux-arm64-glibc", "wrong manifest")
        member("orcad/orcad.js")
        member("orcad/out/cli/index.js")
        node = f"runtimes/node-{runtime}/bin/node"
        for name in (node, "orcad/bin/orca-terminal-host", "orcad/bin/orca-provider-exec",
                     "orcad/bin/orca-worktree-cow-clone"):
            item = member(name)
            header = tar.extractfile(item).read(20)
            require(item.mode & 0o111 and header[:6] == b"\x7fELF\x02\x01"
                    and header[18:20] == b"\xb7\x00", f"expected ARM64 ELF: {name}")
        require(hashlib.file_digest(tar.extractfile(member(node)), "sha256").hexdigest() == runtime,
                "Node digest mismatch")
        return node, manifest[2].split()[1]


def verify(info, candidate=None):
    version, digest, url, size = info
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / ASSET
        subprocess.run(["curl", "-q", "-fsSL", "--proto", "=https", "--retry", "2",
                        "--max-time", "240", "--max-filesize", str(size), "-o", archive, url], check=True)
        require(archive.stat().st_size == size, "archive size mismatch")
        node, node_version = inspect_archive(archive, version, digest)
        print(f"Verified v{version} SHA256={digest}", flush=True)
        if candidate:
            apply(candidate)
            subprocess.run(["./mise/tasks/package"], check=True)
            subprocess.run(["./mise/tasks/test-package", "--inspect"], check=True)
            # Only the disposable ARM64 job executes upstream code.
            subprocess.run(["tar", "-xzf", archive, "--strip-components=1", "-C", tmp], check=True)
            for args, expected in [([], "v" + node_version), (["orcad/out/cli/index.js"], version)]:
                output = subprocess.check_output([f"./{node}", *args, "--version"], cwd=tmp,
                                                 env={"HOME": tmp, "PATH": "/usr/bin:/bin"},
                                                 timeout=60, text=True)
                require(output.strip() == expected, "runtime version mismatch")
                print("Runtime OK:", expected)


BRANCH = "automation/update-orca"
LABEL = "automated-update"
BOT = "github-actions[bot]"
API = f"repos/{REPO}"
WEB = f"https://github.com/{REPO}"


def description(version, digest, sha, run):
    title = f"Update Orca to {version}-1"
    body = (f"https://github.com/{SOURCE}/releases/tag/v{version}\n\n"
            f"Linux ARM64 SHA256: `{digest}`\n\n"
            f"검증한 변경: {WEB}/commit/{sha}\n\n"
            f"검증 실행: {WEB}/actions/runs/{run}\n\n"
            "ARM64 Linux에서 배포본 구조와 Node·CLI 버전, 두 deb 구성을 확인했습니다. "
            "Termux 시험 중에는 testing 라벨을 유지하세요. 공개 APT 배포는 별도 Release가 필요합니다.")
    return title, body


def managed(pr):
    require(pr["user"]["login"] == BOT and pr["head"]["repo"]["full_name"] == REPO
            and pr["head"]["ref"] == BRANCH and pr["base"]["ref"] == "main"
            and not pr["draft"] and LABEL in {x["name"] for x in pr["labels"]},
            "not a managed update PR")
    sha = pr["head"]["sha"]
    title = re.fullmatch(rf"Update Orca to ({VERSION})-1", pr["title"])
    digest = re.search(r"SHA256: `([0-9a-f]{64})`", pr["body"])
    run = re.search(r"/actions/runs/([0-9]+)", pr["body"])
    require(title and digest and run and re.fullmatch("[0-9a-f]{40}", sha)
            and description(title[1], digest[1], sha, run[1]) == (pr["title"], pr["body"]),
            "PR head or description changed; inspect manually")
    return title[1], digest[1]


def state():
    owner = REPO.split("/")[0]
    pulls = github(f"{API}/pulls?state=all&head={owner}:{BRANCH}&sort=created&direction=desc")
    labeled = github(f"{API}/issues?state=open&labels={LABEL}")
    opened = [p for p in pulls if p["state"] == "open"]
    require(len(opened) <= 1 and {p["number"] for p in opened} ==
            {i["number"] for i in labeled if "pull_request" in i}, "conflicting update PRs")
    if opened:
        return opened[0]
    if pulls:
        require(pulls[0]["merged_at"], "closed without merge; review before resuming")
        return pulls[0]
    return None


def plan(pr, version, digest, manual):
    if pr is None:
        return "publish"
    if "testing" in {x["name"] for x in pr["labels"]}:
        return "hold"
    previous, prior_hash = managed(pr)
    if version == previous:
        require(digest == prior_hash, "digest changed for proposed version")
        return "skip"
    if version_number(version) < version_number(previous):
        return "validate" if manual else "skip"
    return "publish"


def snapshot(pr):
    return f"{pr['number']}:{pr['state']}:{pr['head']['sha']}" if pr else "new"


def apply(edits):
    for path, text in edits.items():
        path.write_text(text)


def main(mode, tag=""):
    info = metadata(tag)
    version, digest, _, _ = info
    edits = changes(version, digest)
    if not edits:
        print(f"Skipping v{version}: not newer than main")
        return
    if mode == "probe":
        pr = state()
        action = plan(pr, version, digest, bool(tag))
        print(f"v{version}: {action}")
        if action in ("hold", "skip"):
            return
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"tag=v{version}\ndigest={digest}\naction={action}\nsnapshot={snapshot(pr)}\n")
        return
    if mode in ("publish", "validate"):
        require(digest == os.environ["EXPECTED_SHA256"] and tag == "v" + version, "release changed")
    else:
        require(mode in ("check", "update"), "invalid mode")
    if mode == "publish":
        propose(version, digest, edits)
    else:
        verify(info, edits if mode == "validate" else None)
        if mode == "update":
            apply(edits)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def guard(version, digest, base):
    require(base == github(f"{API}/commits/main")["sha"], "main moved, rerun workflow")
    pr = state()
    require(snapshot(pr) == os.environ["EXPECTED_PR"] and plan(pr, version, digest, False) == "publish",
            "PR moved or paused during validation")
    return pr


def wait_for_head(pr, sha):
    # GitHub may still return the previous PR tip immediately after a push.
    for delay in (0, 1, 2, 4, 8, 16):
        time.sleep(delay)
        current = github(f"{API}/pulls/{pr['number']}")
        require(current["state"] == "open" and current["title"] == pr["title"]
                and current["body"] == pr["body"] and not current["draft"]
                and current["base"]["ref"] == "main"
                and {x["name"] for x in current["labels"]} == {x["name"] for x in pr["labels"]},
                "PR changed after push; inspect manually")
        if current["head"]["sha"] == sha:
            return
        require(current["head"]["sha"] == pr["head"]["sha"], "unexpected PR tip")
    raise ValueError("PR head did not catch up; inspect manually")


def propose(version, digest, edits):
    base = git("rev-parse", "HEAD")
    pr = guard(version, digest, base)
    active = pr and pr["state"] == "open"
    ref = "refs/heads/" + BRANCH
    remote = git("ls-remote", "origin", ref)
    parents = ["-p", base]
    if remote:
        require(pr and remote.split()[0] == pr["head"]["sha"], "unexpected branch tip")
        old = pr["head"]["sha"]
        git("fetch", "--no-tags", "origin", ref)
        require(git("rev-parse", "FETCH_HEAD") == old, "concurrent push")
        if active:
            # Never check out or execute PR files in the write job.
            previous = changes(*managed(pr))
            common = git("merge-base", base, old)
            require(previous and set(git("diff", "--name-only", common, old).splitlines())
                    == set(map(str, previous)), "unexpected PR files")
            for path, expected in previous.items():
                require(git("show", f"{old}:{path}") + "\n" == expected, "unexpected PR content")
            parents = ["-p", old]
            # Keep unrelated main changes out of each version commit.
            require(not git("diff", "--name-only", common, base, "--", *edits), "main pins changed")
            git("read-tree", common)
        elif git("merge-base", base, old) != old:
            # Squash/rebase left the merged tip outside main. Preserve its ancestry.
            parents += ["-p", old]
    else:
        require(not active, "open PR branch disappeared")
    apply(edits)
    git("add", "--", *edits)
    run = os.environ["GITHUB_RUN_ID"]
    sha = git("-c", f"user.name={BOT}", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
              "commit-tree", git("write-tree"), *parents, "-m", f"Update Orca to {version}-1",
              "-m", f"Validation: {WEB}/actions/runs/{run}")
    title, body = description(version, digest, sha, run)
    guard(version, digest, base)
    git("-c", "credential.helper=!gh auth git-credential", "push", "origin", f"{sha}:{ref}")
    if active:
        wait_for_head(pr, sha)
        subprocess.run(["gh", "api", "--silent", "-X", "PATCH", f"{API}/pulls/{pr['number']}",
                        "-f", "title=" + title, "-f", "body=" + body], check=True)
    else:
        subprocess.run(["gh", "pr", "create", "--repo", REPO, "--base", "main", "--head", BRANCH,
                        "--label", LABEL, "--title", title, "--body", body], check=True)
    print(f"Published v{version}: {sha}")


if __name__ == "__main__":
    main(*sys.argv[1:])
