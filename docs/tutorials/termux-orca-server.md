# Termux에서 Orca 서버를 설치하고 휴대폰 연결하기

새 Android ARM64 기기 한 대에서 서버와 Orca 모바일 앱을 연결합니다. 이번에는 서버를 시작할 때마다 같은 기기로 접속할 수 있도록 주소를 고정합니다. 기존 설치나 프로필이 있는 기기는 [검증 범위](../reference/paths-and-versions.md)를 먼저 확인하세요.

## 1. 앱과 기기 준비

[F-Droid의 Termux](https://f-droid.org/packages/com.termux/)와 Orca 모바일 앱을 설치합니다. Termux를 열고 다음을 실행합니다. 명령은 모두 Termux의 Bash에서 실행합니다.

```sh
cd "$HOME"
uname -m
uname -o
printf '%s\n' "$PREFIX"
```

순서대로 `aarch64`, `Android`, `/data/data/com.termux/files/usr`가 나오는지 확인합니다. 설치 파일은 실행 권한과 로컬 소켓을 지원하는 Termux 홈에 둡니다. 공유 저장소 권한과 루트 권한은 필요 없습니다.

## 2. 두 저장소 등록

먼저 glibc 패키지를 제공하는 저장소와 공개키 확인 도구를 준비합니다.

```sh
pkg update
pkg install glibc-repo curl gnupg
```

이제 [커뮤니티 APT 최초 등록](../how-to/apt.md)에서 **공개키 지문 대조와 저장소 등록**을 완료하고 여기로 돌아옵니다. 이미 설치한 패키지 준비 단계는 건너뜁니다.

```sh
pkg update
apt-cache policy orca glibc gcc-libs-glibc patchelf-glibc ca-certificates-glibc
```

서명 오류가 없고 다섯 패키지 모두 후보 버전이 보이면 다음으로 넘어갑니다. `orca`의 출처는 `https://rino0601.github.io/orca-termux/apt`의 `stable/main`입니다. glibc 색인이 없으면 APT가 설치 계획을 세울 수 없으므로 두 저장소 등록 후 색인 갱신을 마쳐야 합니다.

## 3. 패키지 설치

이 실습은 기본 구성으로 진행합니다. 공개판 1.4.326-1에는 기본 구성만 있습니다. 메타패키지 배포 후에는 [설치 구성 선택](../how-to/apt.md)에서 필요한 도구를 함께 고를 수 있습니다.

```sh
pkg install orca
. "$PREFIX/etc/profile.d/start-services.sh"
dpkg-query -W orca
orca-ide-termux --version
```

APT가 위의 glibc 관련 네 패키지와 서비스 도구 등 필수 의존성을 자동 설치합니다. 이어서 Orca 설치 관리자가 공식 Linux ARM64 배포본을 내려받아 고정된 SHA-256으로 검증합니다. GitHub에 접속할 수 있어야 합니다. 패키지 버전에는 끝에 개정 번호가 붙습니다. 예를 들어 `1.4.326-1`의 서버 출력은 `1.4.326`입니다. 오류가 있으면 [설치 실패 진단](../how-to/diagnose-server-not-starting.md)을 따릅니다.

## 4. 같은 기기에서 시작

```sh
printf '%s\n' 127.0.0.1 > "$HOME/.config/orca/pairing-address"
sv-enable orca
sv status orca
```

`run: orca:`와 PID가 보입니다. 잠시 뒤 런타임도 확인합니다.

```sh
orca-ide-termux status --json
```

`app.running`이 true이고 `runtime.state`가 ready, `runtime.reachable`이 true가 될 때까지 기다렸다가 다시 확인합니다. 프로세스가 실행 중이어도 준비에는 시간이 걸립니다.

## 5. 모바일 앱과 연결

```sh
orca-pair 127.0.0.1
```

QR과 `orca://` 링크가 표시됩니다. 같은 휴대폰에서 링크를 길게 눌러 Orca 앱으로 열고 연결을 승인합니다. 링크가 선택되지 않으면 [링크 열기](../how-to/get-mobile-pairing-link.md)를 따릅니다. 링크와 QR은 터미널 접근을 허용할 수 있으므로 혼자 볼 수 있는 곳에서만 사용합니다.

```sh
orca-ide-termux pair devices
sv status orca
```

연결한 기기가 목록에 있고 앱에서 서버에 접근할 수 있는지 확인합니다. 새 Termux 세션에서도 같은 PID가 보이면 설치가 끝났습니다. 다음에는 [재부팅 후 자동 시작](../how-to/enable-autostart.md) 또는 [다른 기기 연결](../how-to/network.md)을 진행할 수 있습니다.
