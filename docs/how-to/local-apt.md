# 개발자용 로컬 APT 시험하기

Android ARM64 Termux의 개인 홈에 저장소를 둡니다. 로컬 개발판은 이 기기에서만 쓰며 [공개 APT](apt.md)와 키, 버전, 설치 우선순위가 다릅니다. 운영 서버가 있는 기기에서는 설치 시뮬레이션과 다운로드까지만 진행하세요.

## 빌드와 최초 등록

[문서 빌드 준비](run-setup.md)를 마치고 저장소 루트에서 실행합니다. 경로에 공백이 없어야 합니다.

```sh
pkg install gnupg dpkg util-linux coreutils
mise run repo-local
mise run register-local
apt-get update
apt-cache policy orca orca-github
```

첫 실행은 `~/.local/share/orca-termux-local-gpg`에 전용 개인키를 만들고 지문을 표시합니다. 이 디렉터리는 소유자 전용입니다. 개인키는 백업할 때도 저장소와 공유 저장소 밖에 두세요. Git이 무시하는 `build/apt`에는 설치 관리자와 메타패키지의 deb, 색인, 서명과 공개키만 생깁니다.

등록 작업은 `packaging/apt/orca-local.list.in`에 전용 키와 로컬 저장소의 절대경로를 넣고 `packaging/apt/orca-local.pref`를 그대로 복사합니다. 다음 세 파일을 `$PREFIX/etc/apt` 아래에 관리합니다.

| 파일 | 용도 |
| --- | --- |
| `keyrings/orca-local.gpg` | 개발 전용 공개키 |
| `sources.list.d/orca-local.list` | 프로젝트의 `file://` 절대경로와 이 키만 허용하는 `signed-by` |
| `preferences.d/orca-local` | 출처 `Orca-Termux-Local`의 orca와 orca-github에 우선순위 -1 적용 |

기존 기본 패키지 전용 등록이 있다면 색인 갱신 전에 `mise run register-local`을 다시 실행합니다. 이전 작업이 생성한 기본 패키지 전용 우선순위 파일과 정확히 일치하면 두 패키지용으로 전환합니다. 등록을 반복해도 항목은 하나입니다. 그 밖에 기존 내용이 다르다면 덮어쓰지 않고 멈춥니다. 공개 저장소가 없으면 기본 후보는 없고, 두 저장소가 있으면 공개판이 기본 후보입니다. 정책 표에서 개발 버전 바로 옆의 **-1**을 확인합니다. 아래 출처 줄의 1은 `NotAutomatic: yes`에 따른 저장소 기본값입니다.

## 설치 없이 확인

두 패키지가 같은 개발 버전을 씁니다. 우선순위가 음수이므로 의존하는 로컬 패키지도 모두 버전을 지정합니다. 첫 번째 시뮬레이션에서는 서버만 설치되고 두 번째에서는 gh, git, openssh가 추가되는지 확인합니다.

```sh
version=$(sed -n 's/^Version: //p' build/apt/dists/stable/main/binary-aarch64/Packages | sort -u)
apt-get -s install "orca=$version"
apt-get -s install "orca=$version" "orca-github=$version"
mkdir -p build/download
for name in orca orca-github; do
    ( cd build/download && apt-get download "$name=$version" ) || break
    file="${name}_${version}_aarch64.deb"
    cmp "build/download/$file" "build/apt/pool/main/o/orca/$file" || break
done
```

버전은 `1.4.326-2~local.날짜시각` 형식입니다. `cmp`가 출력 없이 성공하면 두 파일이 같습니다. 설치 동작은 별도 개발 환경의 `mise run package`와 `mise run test-package`로 시험합니다. 실제 사용자 설치에는 [공개판](apt.md)을 사용합니다. 패키지 이름과 설치 경로는 공개판과 같아 동시에 설치할 수 없습니다.

## 다시 만들거나 해제하기

변경 후 `mise run repo-local`과 `apt-get update`를 다시 실행하고 버전을 새로 읽습니다. 한 번에 한 개발 버전만 유지합니다. 프로젝트를 옮기거나 빌드 결과를 지우기 **전에** 기존 위치에서 다음을 실행합니다.

```sh
mise run register-local -- remove
apt-get update
apt-cache policy orca orca-github
```

로컬 출처가 사라졌는지 확인합니다. 등록 해제는 설치된 프로그램이나 프로필, 개인키를 지우지 않습니다. 키를 새로 만들 때도 먼저 기존 등록을 해제하세요.
