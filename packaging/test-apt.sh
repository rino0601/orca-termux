#!/bin/sh
# Test the public trust boundary and local registration without touching host APT.
set -eu
tmp=$(mktemp -d)
trap 'rm -r -- "$tmp"' EXIT
export PREFIX="$tmp/prefix"
etc="$PREFIX/etc/apt"
public_key=/data/data/com.termux/files/usr/etc/apt/keyrings/orca.gpg
origin=https://rino0601.github.io/orca-termux/apt
printf 'deb [arch=aarch64 signed-by=%s] %s stable main\n' "$public_key" "$origin" |
    cmp - packaging/apt/orca.list
digest=$(sed -n 's/^  list_sha256=//p' docs/how-to/apt.md)
test "$digest" = "$(sha256sum packaging/apt/orca.list | cut -d' ' -f1)"

mkdir -p "$tmp/packaging" "$tmp/build/apt"
cp -R packaging/apt "$tmp/packaging/"
cp mise/tasks/register-local "$tmp/register"
cd "$tmp"
echo fixture > build/apt/orca-local.gpg
list="$etc/sources.list.d/orca-local.list"
pin="$etc/preferences.d/orca-local"
key="$etc/keyrings/orca-local.gpg"
reject() {
    if sh register "$@" 2>/dev/null; then echo 'Unexpected registration success' >&2; exit 1; fi
}
sh register
sh register
printf 'deb [arch=aarch64 signed-by=%s] file://%s/build/apt stable main\n' "$key" "$PWD" | cmp - "$list"
printf 'Package: orca orca-github\nPin: release o=Orca-Termux-Local\nPin-Priority: -1\n' | cmp - "$pin"
cmp build/apt/orca-local.gpg "$key"
sed -i '1s/.*/Package: orca/' "$pin"
sh register
cmp packaging/apt/orca-local.pref "$pin"
echo custom >> "$pin"
reject
reject remove
grep -qx custom "$pin"
cp packaging/apt/orca-local.pref "$pin"
cp "$list" "$etc/sources.list"
reject
unlink "$etc/sources.list"
sh register remove
sh register remove
for f in "$key" "$pin" "$list"; do test ! -e "$f"; done
ln -s "$tmp/missing" "$key"
reject
unlink "$key"
for substitution in 's|@KEY@|/wrong|' 's|file://@REPO@|https://example.invalid|'; do
    sed "$substitution" packaging/apt/orca-local.list.in > bad
    mv packaging/apt/orca-local.list.in original
    mv bad packaging/apt/orca-local.list.in
    reject
    mv original packaging/apt/orca-local.list.in
done
echo 'APT configuration OK'
