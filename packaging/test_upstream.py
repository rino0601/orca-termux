import hashlib
import io
import os
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import upstream as u


class Upstream(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        files = [root / name for name in ("release", "base", "github")]
        files[0].write_text("VERSION=1.4.9\nREVISION=2\nSHA256=" + "0" * 64 + "\n")
        for control in files[1:]:
            control.write_text("Version: 1.4.9-2\n")
        self.enterContext(patch.multiple(u, RELEASE=files[0], CONTROLS=files[1:]))
        base = "https://github.com/stablyai/orca/releases"
        self.asset = dict(name=u.ASSET, state="uploaded", size=100, digest="sha256:" + "a" * 64,
                          browser_download_url=f"{base}/download/v1.4.10/{u.ASSET}")
        self.data = dict(tag_name="v1.4.10", draft=False, prerelease=False, published_at="today",
                         html_url=base + "/tag/v1.4.10", assets=[self.asset])
        self.api = self.enterContext(patch.object(u, "github", return_value=self.data))

    def test_release(self):
        self.assertEqual(u.metadata("")[:2], ("1.4.10", "a" * 64))
        self.api.assert_called_with("repos/stablyai/orca/releases/latest")
        for value in ["v1.4.9", "v01.4.10", "1.4.10", "v1.4.10-rc", "v1.4.10\nextra=1", "../"]:
            with self.assertRaises(ValueError):
                u.metadata(value)
        for obj, name, bad in [(self.data, "draft", True), (self.data, "prerelease", True),
                               (self.data, "html_url", "other"), (self.data, "assets", []),
                               (self.data, "assets", [self.asset] * 2), (self.asset, "digest", None),
                               (self.asset, "browser_download_url", "https://example.org/archive")]:
            with patch.dict(obj, {name: bad}), self.assertRaises(ValueError):
                u.metadata("v1.4.10")

    def test_update(self):
        for version in ["1.4.8", "1.4.9"]:
            self.assertEqual(u.changes(version, "0" * 64), {})
        with self.assertRaises(ValueError):
            u.changes("1.4.9", "a" * 64)
        with patch.object(u, "verify", side_effect=ValueError), self.assertRaises(ValueError):
            u.main("update")
        self.assertIn("REVISION=2", u.RELEASE.read_text())
        with patch.object(u, "verify"):
            u.main("update")
        self.assertEqual(u.RELEASE.read_text(), "VERSION=1.4.10\nREVISION=1\nSHA256=" + "a"*64 + "\n")
        for control in u.CONTROLS:
            self.assertEqual(control.read_text(), "Version: 1.4.10-1\n")

    def proposal(self):
        sha = "c" * 40
        title, body = u.description("1.4.11", "a"*64, sha, "12")
        return dict(number=42, title=title, body=body, draft=False, state="open",
                    head=dict(sha=sha, repo=dict(full_name=u.REPO), ref=u.BRANCH),
                    base=dict(ref="main"), user=dict(login=u.BOT), labels=[dict(name=u.LABEL)])

    def test_rolling(self):
        pr = self.proposal()
        self.assertEqual(u.plan(None, "1.4.10", "b"*64, False), "publish")
        for manual in [False, True]:
            self.assertEqual(u.plan(pr, "1.4.11", "a"*64, manual), "skip")
            self.assertEqual(u.plan(pr, "1.4.10", "b"*64, manual), "validate" if manual else "skip")
        pr["labels"].append(dict(name="testing"))
        self.assertEqual(u.plan(pr, "1.4.12", "b"*64, False), "hold")
        pr["labels"].pop()
        self.assertEqual(u.plan(pr, "1.4.12", "b"*64, False), "publish")
        pr.update(state="closed", merged_at="now")
        self.api.side_effect = [[pr], []]
        self.assertEqual(u.plan(u.state(), "1.4.12", "b"*64, False), "publish")

    def test_conflicts(self):
        pr = self.proposal()
        for field, value in [("labels", []), ("title", "edited"), ("body", "edited"),
                             ("user", dict(login="user")), ("draft", True)]:
            with patch.dict(pr, {field: value}), self.assertRaises(ValueError):
                u.plan(pr, "1.4.12", "b"*64, False)
        with patch.dict(pr["head"], sha="e"*40), self.assertRaises(ValueError):
            u.managed(pr)
        self.api.side_effect = [[pr, pr], []]
        with self.assertRaises(ValueError):
            u.state()
        self.api.side_effect = [dict(sha="main")]
        with patch.dict(os.environ, EXPECTED_PR="new"), patch.object(u, "state", return_value=pr), self.assertRaises(ValueError):
            u.guard("1.4.12", "a"*64, "main")

    @patch("upstream.time.sleep")
    def test_delayed_head(self, sleep):
        pr = self.proposal()
        updated = dict(pr, head=dict(pr["head"], sha="e"*40))
        self.api.side_effect = [pr, updated]
        u.wait_for_head(pr, "e"*40)
        self.assertEqual(sleep.call_count, 2)
        for bad in [updated, dict(pr, title="edited"), dict(pr, labels=[dict(name="testing")])]:
            self.api.side_effect = [bad]
            with self.assertRaises(ValueError):
                u.wait_for_head(pr, "f"*40)

    def test_stale(self):
        with patch.object(u, "propose") as create:
            with patch.dict(os.environ, EXPECTED_SHA256="b"*64), self.assertRaises(ValueError):
                u.main("publish", "v1.4.10")
            create.assert_not_called()

    def test_archive(self):
        path = Path(self.tmp.name) / "archive"
        elf = b"\x7fELF\x02\x01" + bytes(12) + b"\xb7\x00"
        node = hashlib.sha256(elf).hexdigest()
        files = {"VERSION": b"orca 1.4.10\norcad test\nnode 24.1.0\ntarget linux-arm64-glibc",
                 "orcad/.runtime-node": node.encode(), "orcad/.version": b"test",
                 "orcad/.server-target": b"linux-arm64-glibc", "orcad/orcad.js": b"x",
                 "orcad/out/cli/index.js": b"x", f"runtimes/node-{node}/bin/node": elf,
                 "orcad/bin/orca-terminal-host": elf, "orcad/bin/orca-provider-exec": elf,
                 "orcad/bin/orca-worktree-cow-clone": elf}

        def build():
            with tarfile.open(path, "w:gz") as tar:
                for name, value in files.items():
                    item = tarfile.TarInfo("orca-server-1.4.10-linux-arm64/" + name)
                    item.mode, item.size = 0o755, len(value)
                    tar.addfile(item, io.BytesIO(value))
            return hashlib.sha256(path.read_bytes()).hexdigest()

        self.assertEqual(u.inspect_archive(path, "1.4.10", build())[1], "24.1.0")
        with self.assertRaises(ValueError):
            u.inspect_archive(path, "1.4.10", "0"*64)
        for field in ["../escape", "orcad/.runtime-node", "orcad/bin/orca-terminal-host", "VERSION"]:
            with patch.dict(files, {field: b"bad"}), self.assertRaises(ValueError):
                u.inspect_archive(path, "1.4.10", build())


if __name__ == "__main__":
    unittest.main()
