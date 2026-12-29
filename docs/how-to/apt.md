# 서명된 저장소에서 Orca 설치하기

새 Android ARM64 Termux용 커뮤니티 저장소입니다. Termux 공식 저장소에 등재된 패키지가 아닙니다. 이 경로와 [소스 설치](../tutorials/termux-orca-server.md) 중 하나만 사용합니다. 기존 설치나 수동 프로필을 발견하면 설치가 중단됩니다.

## 최초 등록

기본 배포판의 Termux 홈에서 진행합니다. `uname -m`이 `aarch64`인지 확인합니다. glibc 패키지 색인은 별도로 활성화해야 합니다.

```sh
pkg update
pkg install glibc-repo curl gnupg
pkg update
```

[공개키](https://rino0601.github.io/orca-termux/keys/orca.gpg)를 받아 **별도로 신뢰한 저장소 사본이나 관리자에게 확인한 지문**과 대조합니다. 이 릴리즈의 전체 지문은 `31903C49963763BD311BDB0BEF44C25C1F8981AA`입니다. 불일치하면 중단합니다.

```sh
(
  set -eu
  tmp=$(mktemp)
  trap 'rm "$tmp"' EXIT
  base=https://rino0601.github.io/orca-termux
  curl -fsSL "$base/keys/orca.gpg" -o "$tmp"
  expected=31903C49963763BD311BDB0BEF44C25C1F8981AA
  actual=$(gpg --batch --show-keys --with-colons "$tmp" | awk -F: '$1=="fpr"{print $10}')
  test "$actual" = "$expected"
  key="$PREFIX/etc/apt/keyrings/orca.gpg"
  install -Dm644 "$tmp" "$key"
  printf 'deb [arch=aarch64 signed-by=%s] %s/apt stable main\n' "$key" "$base" > "$PREFIX/etc/apt/sources.list.d/orca.list"
)
```

공개키는 이 저장소에만 적용됩니다. 서명 오류가 나면 기기 시간과 지문을 확인하고, 검증을 비활성화하지 마세요.

## 설치와 연결

```sh
pkg update
apt-cache policy orca
pkg install orca
. "$PREFIX/etc/profile.d/start-services.sh"
orca-ide-termux --version
```

새 소스의 후보가 표시되는지 확인한 뒤 설치합니다. 최초 버전은 `1.4.326-1`입니다. deb에는 설치 관리자만 들어 있습니다. 기기에서 GitHub의 공식 Linux ARM64 배포본을 내려받아 패키지에 고정된 SHA-256과 대조합니다. curl 요청이 가능해야 합니다.

```sh
printf '%s\n' 127.0.0.1 > "$HOME/.config/orca/pairing-address"
sv-enable orca
sv status orca
orca-ide-termux status --json
```

ready가 되면 `orca-pair 127.0.0.1`로 같은 기기에서 링크를 열고 [모바일 연결](get-mobile-pairing-link.md)을 확인합니다. 재부팅 자동 시작은 [부팅 설정](enable-autostart.md)을 따릅니다.

## 이전 deb 보관

성공적으로 설치한 직후 현재 버전이 공개 색인에 있을 때 실행합니다. 새 릴리즈가 배포되면 이전 버전은 색인에서 빠집니다. 이 파일은 설치 관리자만 담고 있어 오프라인 복구에는 사용할 수 없습니다.

```sh
mkdir -p "$HOME/orca-debs"
( cd "$HOME/orca-debs" && apt download "orca=$(dpkg-query -W -f='${Version}' orca)" )
```

## 업데이트와 실패 복구

로컬 Termux에서 진행합니다. 원격 작업을 저장하고 [중지 및 백업](upgrade.md) 단계까지 수행합니다. 소스 설치기의 교체·롤백 명령은 사용하지 않습니다.

```sh
sv-disable orca
sv status orca
pkg update
apt-cache policy orca
pkg install orca
orca-ide-termux --version
```

`pkg install orca`는 후보 버전으로 이 패키지만 갱신합니다. 전체 패키지를 갱신하려면 같은 중지 상태에서 `pkg upgrade`를 실행합니다. 성공 후 원래 활성 상태였다면 `sv-enable orca`로 시작하고 ready를 확인합니다.

- 서비스가 실행 중이면 사전 검사가 중단됩니다. 서비스 관리자를 먼저 시작하고 `sv-disable orca` 후 다시 시도합니다.
- 다운로드, 해시 또는 사전 실행 검사 실패 시 기존 설치는 유지됩니다. 네트워크와 공간을 확인한 뒤 `dpkg --configure orca`로 재시도합니다. 해시가 계속 다르면 설치를 멈추고 관리자에게 알립니다.
- 교체 후 장애가 발생하면 서비스를 꺼 둡니다. 직전 프로그램은 `~/.local/share/orca-server.previous`에 있습니다. 이전에 인증한 deb를 보관했다면 `apt install --allow-downgrades "$HOME"/orca-debs/orca_1.4.326-1_aarch64.deb`처럼 실제 백업 파일로 되돌립니다. 이때도 해당 버전 원본 다운로드가 필요합니다. 이전 설치본과 프로필은 복구가 끝날 때까지 보존하세요.

## 제거

[부팅 설정](disable-autostart.md)까지 해제하려면 패키지의 비교용 원본이 남아 있는 제거 전에 진행합니다.

```sh
sv-disable orca
sv status orca
pkg uninstall orca
```

관리하는 실행 파일과 심볼릭 링크만 제거하고 서비스 정의는 감독 경로 밖으로 옮깁니다. 프로필과 로그, 이전 백업, 선택 설치한 부팅 파일은 남습니다. 재설치하면 패키지 관리 표식이 있는 프로필을 재사용합니다. [자동 시작 해제](disable-autostart.md)는 별도입니다.

저장소 등록도 해제하려면 이 안내로 만든 두 파일만 지웁니다.

```sh
rm "$PREFIX/etc/apt/sources.list.d/orca.list" "$PREFIX/etc/apt/keyrings/orca.gpg"
pkg update
```
