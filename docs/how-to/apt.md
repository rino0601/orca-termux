# 서명된 저장소에서 Orca 설치하기

새 Android ARM64 Termux용 커뮤니티 저장소입니다. Termux 공식 저장소에 등재된 패키지가 아닙니다. 지원하는 설치 명령은 `pkg install orca`입니다. 처음이라면 [첫 설치와 모바일 연결](../tutorials/termux-orca-server.md)을 따라가세요. 기존 설치나 수동 프로필을 발견하면 설치가 중단됩니다.

## 최초 등록

기본 배포판의 Termux 홈에서 진행합니다. `uname -m`이 `aarch64`인지 확인합니다. glibc 패키지 색인은 별도로 활성화해야 합니다.

```sh
pkg update
pkg install glibc-repo curl gnupg
```

`glibc-repo`는 Termux에 glibc 저장소 주소를 추가합니다. `curl`과 `gnupg`는 아래 공개키 다운로드와 지문 확인에 씁니다. APT는 설치를 시작하기 전에 현재 색인으로 의존성을 계산합니다. glibc 색인이 없는 새 기기에서는 `glibc-repo`와 `orca`를 한 번에 설치할 수 없습니다. 두 저장소를 등록한 뒤 아래 설치 단계에서 `pkg update`를 실행하세요.

### 공개키 지문 대조와 저장소 등록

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
  list="$PREFIX/etc/apt/sources.list.d/orca.list"
  for path in "$key" "$list"; do
    if [ -e "$path" ] || [ -L "$path" ]; then
      echo "기존 등록을 확인하세요: $path" >&2
      exit 1
    fi
  done
  install -Dm644 "$tmp" "$key"
  printf 'deb [arch=aarch64 signed-by=%s] %s/apt stable main\n' "$key" "$base" > "$list"
)
```

공개키는 이 저장소에만 적용됩니다. 서명 오류가 나면 기기 시간과 지문을 확인하고, 검증을 비활성화하지 마세요.

## 설치와 연결

```sh
pkg update
apt-cache policy orca glibc gcc-libs-glibc patchelf-glibc ca-certificates-glibc
```

`orca`는 `https://rino0601.github.io/orca-termux/apt`에서, 나머지 네 패키지는 Termux glibc 저장소에서 후보 버전이 표시되어야 합니다. 서명 오류나 후보 누락이 있으면 [색인부터 점검](diagnose-server-not-starting.md)하세요.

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
