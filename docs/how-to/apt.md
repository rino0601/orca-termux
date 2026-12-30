# 서명된 저장소에서 Orca 설치하기

새 Android ARM64 Termux용 커뮤니티 저장소입니다. Termux 공식 저장소에 등재된 패키지가 아닙니다. 기본 설치 명령은 `pkg install orca`입니다. 처음이라면 [첫 설치와 모바일 연결](../tutorials/termux-orca-server.md)을 따라가세요. 기존 설치나 수동 프로필을 발견하면 설치가 중단됩니다.

## 최초 등록

기본 배포판의 Termux 홈에서 진행합니다. `uname -m`이 `aarch64`인지 확인합니다. glibc 패키지 색인은 별도로 활성화해야 합니다.

```sh
pkg update
pkg install glibc-repo curl gnupg
```

`glibc-repo`는 Termux에 glibc 저장소 주소를 추가합니다. `curl`과 `gnupg`는 아래 공개키 다운로드와 지문 확인에 씁니다. APT는 설치를 시작하기 전에 현재 색인으로 의존성을 계산합니다. glibc 색인이 없는 새 기기에서는 `glibc-repo`와 `orca`를 한 번에 설치할 수 없습니다. 두 저장소를 등록한 뒤 아래 설치 단계에서 `pkg update`를 실행하세요.

### 공개키 지문 대조와 저장소 등록

저장소를 복제할 필요가 없습니다. 표준 Termux의 [등록 파일](https://rino0601.github.io/orca-termux/orca.list)과 [공개키](https://rino0601.github.io/orca-termux/keys/orca.gpg)를 받아 **별도로 신뢰한 저장소 사본이나 관리자에게 확인한 지문**과 대조합니다. 이 릴리즈의 전체 지문은 `31903C49963763BD311BDB0BEF44C25C1F8981AA`입니다. 불일치하면 중단합니다.

```sh
(
  set -euo pipefail
  test "$PREFIX" = /data/data/com.termux/files/usr
  tmp=$(mktemp -d)
  trap 'rm -r -- "$tmp"' EXIT
  base=https://rino0601.github.io/orca-termux
  curl -fsS --proto '=https' "$base/keys/orca.gpg" -o "$tmp/orca.gpg"
  curl -fsS --proto '=https' "$base/orca.list" -o "$tmp/orca.list"
  expected=31903C49963763BD311BDB0BEF44C25C1F8981AA
  actual=$(gpg --batch --show-keys --with-colons "$tmp/orca.gpg" | awk -F: '$1=="fpr"{print $10}')
  test "$actual" = "$expected"
  list_sha256=e3d6526ff8f3941f6520b3f1fc2d0ef714fd02b703cd4ec6e09a24db7b8d0af9
  printf '%s  %s\n' "$list_sha256" "$tmp/orca.list" | sha256sum -c -
  etc="$PREFIX/etc/apt"
  key="$etc/keyrings/orca.gpg"
  list="$etc/sources.list.d/orca.list"
  for f in "$etc/sources.list" "$etc"/sources.list.d/*.list "$etc"/sources.list.d/*.sources; do
    if [ "$f" != "$list" ] && [ -f "$f" ] && grep -Fq -e "$base/apt" -e "$key" "$f"; then
      echo "기존 등록을 확인하세요: $f" >&2
      exit 1
    fi
  done
  for path in "$key" "$list"; do
    if [ -e "$path" ] || [ -L "$path" ]; then
      test -f "$path" && test ! -L "$path" && cmp -s "$tmp/${path##*/}" "$path" || {
        echo "기존 파일을 확인하세요: $path" >&2
        exit 1
      }
    fi
  done
  if [ ! -e "$key" ]; then install -Dm644 "$tmp/orca.gpg" "$key"; fi
  if [ ! -e "$list" ]; then install -Dm644 "$tmp/orca.list" "$list"; fi
)
```

등록 파일의 SHA-256은 `https://rino0601.github.io/orca-termux/apt`의 `stable main`, aarch64와 전용 `signed-by` 경로가 지정된 한 줄 전체를 검증합니다. 공개키는 이 저장소에만 적용됩니다. 이전 방식으로 등록한 동일한 파일은 그대로 사용합니다. 검사 오류가 나면 설치를 멈추고 기존 파일과 다른 저장소 등록을 확인하세요. 서명 오류가 나면 기기 시간과 지문을 확인하고, 검증을 비활성화하지 마세요.

## 설치 구성 선택

공개판 `1.4.326-1`에서는 `orca`만 제공합니다. 아래 메타패키지는 두 패키지를 포함한 정식 Release가 배포되고 색인을 갱신한 뒤 사용할 수 있습니다. main의 문서 갱신만으로는 패키지가 추가되지 않습니다.

| 원하는 기능 | 실행할 명령 한 가지 | 구성 |
| --- | --- | --- |
| 서버와 모바일 연결 | `pkg install orca` | 기본 서버와 필수 의존성 |
| GitHub 작업 | `pkg install orca-github` | orca, gh, git, openssh |

기본 패키지의 `Suggests`는 선택 도구 세 개를 안내합니다. 기본 APT 설정에서는 이 도구들을 자동 설치하지 않습니다. 메타패키지는 의존성으로 도구를 추가합니다. 서버와 서비스는 한 벌만 설치됩니다. GitHub 인증은 [gh 로그인](install-gh.md)을 따르세요.

## 설치와 연결

```sh
pkg update
apt-cache policy orca glibc gcc-libs-glibc patchelf-glibc ca-certificates-glibc
```

`orca`는 `https://rino0601.github.io/orca-termux/apt`에서, 나머지 네 패키지는 Termux glibc 저장소에서 후보 버전이 표시되어야 합니다. 서명 오류나 후보 누락이 있으면 [색인부터 점검](diagnose-server-not-starting.md)하세요.

추가 구성을 원하면 `apt-cache policy orca-github`로 원하는 패키지의 공개 후보를 확인하세요. 아래 첫 줄만 표에서 선택한 명령으로 바꿉니다. 기존 서버에 도구를 추가할 때 서버도 갱신될 예정이면 먼저 [중지와 백업](upgrade.md)을 진행하세요.

```sh
pkg install orca
. "$PREFIX/etc/profile.d/start-services.sh"
orca-ide-termux --version
```

APT가 동적 로더(`glibc`), C++ 런타임(`gcc-libs-glibc`), ELF 수정 도구(`patchelf-glibc`), Node용 인증서(`ca-certificates-glibc`)와 서비스 도구(`termux-services`, `runit`) 등을 함께 설치합니다. Wi-Fi 주소 자동 탐지용 Termux:API와 재부팅 자동 시작용 Termux:Boot는 선택 사항입니다.

deb에는 설치 관리자와 실행 스크립트가 들어 있습니다. 기기에서 GitHub의 공식 Linux ARM64 배포본을 내려받아 패키지에 고정된 SHA-256과 대조합니다. curl 요청이 가능해야 합니다.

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

[서비스 중지, 백업, 패키지 업데이트와 복구](upgrade.md)를 순서대로 진행합니다. 재설치 전에 기존 설정 파일을 지우지 마세요.

## 제거

메타패키지를 제거하면 자동 설치된 의존 패키지가 나중에 정리 대상이 될 수 있습니다. 유지할 항목은 먼저 수동 설치로 표시합니다. GitHub 구성에서 서버만 유지하려면 아래처럼 제거 계획을 확인하세요.

```sh
apt-mark manual orca
apt-get -s remove orca-github
pkg uninstall orca-github
```

계속 쓸 도구도 `apt-mark manual git`처럼 표시합니다. 자동 설치된 도구가 남으면 `apt-get -s autoremove`로 다른 패키지까지 포함되는지 확인하세요.

서버까지 제거하면 이를 요구하는 메타패키지도 제거 대상입니다. `apt-get -s remove orca`로 목록을 확인하고 다음 절차를 따르세요.

[부팅 설정](disable-autostart.md)까지 해제하려면 패키지의 비교용 원본이 남아 있는 제거 전에 진행합니다.

```sh
sv-disable orca
sv status orca
```

`down: orca:`를 확인한 뒤 제거합니다.

```sh
pkg uninstall orca
```

관리하는 실행 파일과 심볼릭 링크만 제거하고 서비스 정의는 감독 경로 밖으로 옮깁니다. 프로필과 로그, 이전 백업, 선택 설치한 부팅 파일은 남습니다. 재설치하면 패키지 관리 표식이 있는 프로필을 재사용합니다. [자동 시작 해제](disable-autostart.md)는 별도입니다.

저장소 등록도 해제하려면 이 안내로 만든 두 파일만 지웁니다.

```sh
rm "$PREFIX/etc/apt/sources.list.d/orca.list" "$PREFIX/etc/apt/keyrings/orca.gpg"
pkg update
```
