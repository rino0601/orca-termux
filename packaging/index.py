"""Create a single-architecture Debian repository from one version of the package set."""
import gzip
import hashlib
import shutil
import subprocess
import sys
from email.parser import Parser
from email.utils import formatdate
from pathlib import Path

deb = Path(sys.argv[1])
local = len(sys.argv) == 3
root = Path(sys.argv[2]) if local else Path("site/apt")
suite = root / "dists/stable"
binary = suite / "main/binary-aarch64"
pool = root / "pool/main/o/orca"
pool.mkdir(parents=True, exist_ok=True)
binary.mkdir(parents=True, exist_ok=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


version = subprocess.check_output(["dpkg-deb", "-f", deb, "Version"], text=True).strip()
records = []
for name in ("orca", "orca-github"):
    source = deb.with_name(f"{name}_{version}_aarch64.deb")
    fields = subprocess.check_output(["dpkg-deb", "-f", source], text=True).rstrip()
    control = Parser().parsestr(fields)
    if (control["Package"], control["Version"], control["Architecture"]) != (name, version, "aarch64"):
        raise ValueError(f"Unexpected control in {source}")
    target = pool / source.name
    shutil.copyfile(source, target)
    records.append(f"{fields}\nFilename: {target.relative_to(root)}\n"
                   f"Size: {target.stat().st_size}\nSHA256: {digest(target)}\n\n")
data = "".join(records).encode()
(binary / "Packages").write_bytes(data)
(binary / "Packages.gz").write_bytes(gzip.compress(data, mtime=0))
with (suite / "Release").open("w") as out:
    origin = "Orca-Termux-Local" if local else "Orca Termux"
    out.write(f"Origin: {origin}\nLabel: {origin}\nSuite: stable\nCodename: stable\n")
    if local:
        out.write("NotAutomatic: yes\n")
    out.write(f"Date: {formatdate(usegmt=True)}\nArchitectures: aarch64\nComponents: main\nSHA256:\n")
    for path in sorted(binary.glob("Packages*")):
        out.write(f" {digest(path)} {path.stat().st_size} {path.relative_to(suite)}\n")
