"""Check stable Orca releases and propose changes to the three version pins."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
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


def duplicate(branch):
    owner = REPO.split("/")[0]
    pulls = github(f"repos/{REPO}/pulls?state=all&base=main&head={owner}:{branch}")
    if pulls:
        print(f"Skipping existing PR #{int(pulls[0]['number'])}")
    return bool(pulls)


def apply(edits):
    for path, text in edits.items():
        path.write_text(text)


def main(mode, tag=""):
    info = metadata(tag)
    version, digest, _, _ = info
    edits = changes(version, digest)
    if not edits:
        print(f"Skipping v{version}: not newer")
        return
    branch = f"automation/orca-v{version}"
    if mode in ("probe", "publish") and duplicate(branch):
        return
    if mode == "probe":
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"tag=v{version}\ndigest={digest}\n")
        return
    if mode in ("publish", "validate"):
        require(digest == os.environ["EXPECTED_SHA256"] and tag == "v" + version, "release changed")
    else:
        require(mode in ("check", "update"), "invalid mode")
    if mode != "publish":
        verify(info, edits if mode == "validate" else None)
    if mode in ("check", "validate"):
        return
    apply(edits)
    if mode == "publish":
        create_pr(version, digest, branch)


def create_pr(version, digest, branch):
    def run(*args):
        subprocess.run(args, check=True)

    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    require(head == github(f"repos/{REPO}/commits/main")["sha"], "main moved, rerun workflow")
    title = f"Update Orca to {version}-1"
    run("git", "switch", "-c", branch)
    run("git", "-c", "user.name=github-actions[bot]", "-c",
        "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "--only", "-m", title, "--", RELEASE, *CONTROLS)
    run("git", "-c", "credential.helper=!gh auth git-credential", "push", "origin", f"HEAD:refs/heads/{branch}")
    body = (f"https://github.com/{SOURCE}/releases/tag/v{version}\n\n"
            f"Linux ARM64 SHA256: `{digest}`\n\n"
            f"검증 실행: https://github.com/{REPO}/actions/runs/{os.environ['GITHUB_RUN_ID']}\n\n"
            "ARM64 Linux에서 배포본 구조와 Node·CLI 버전, 두 deb 구성을 확인했습니다. "
            "병합 전 Termux 설치·교체 결과를 검토하세요. 공개 APT 배포는 별도 Release가 필요합니다.")
    run("gh", "pr", "create", "--repo", REPO, "--base", "main", "--head", branch,
        "--title", title, "--body", body)


if __name__ == "__main__":
    main(*sys.argv[1:])
