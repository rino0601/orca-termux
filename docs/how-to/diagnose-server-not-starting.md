# 설치와 시작 실패 진단하기

실패한 단계부터 확인합니다. 서비스가 실행 중인 상태에서 두 번째 서버를 띄우지 마세요.

## APT에서 설치 후보를 찾지 못할 때

`not installable`이나 `Candidate: (none)`이 나오면 먼저 `pkg update`의 오류를 확인합니다. glibc 패키지가 누락되면 `pkg install glibc-repo`로 저장소를 활성화하고 `pkg update`로 색인을 다시 받습니다. Orca 후보가 없으면 [저장소 등록과 지문](apt.md)을 확인합니다. 후보가 모두 보인 뒤 `pkg install orca`를 다시 실행합니다.

## 설치기가 멈출 때

```sh
uname -m
command -v flock sv curl
ls -l "$PREFIX/glibc/lib/ld-linux-aarch64.so.1" "$PREFIX/glibc/bin/patchelf"
ls -ld "$HOME/.config/orca" "$HOME/.local/share/orca-server" "$PREFIX/var/service/orca"
```

- 실행 파일이 없으면 [패키지 준비](../tutorials/termux-orca-server.md)를 반복합니다. 처음 설치할 때는 마지막 세 경로가 없어야 합니다. 제거 뒤 남은 패키지 프로필은 재사용할 수 있습니다.
- SHA-256 오류나 404가 나오면 [패키지의 복구 절차](upgrade.md)에서 네트워크와 배포본 상태를 확인합니다. 검증을 건너뛰지 않습니다.
- 기존 설치가 감지되면 덮어쓰기를 중단합니다. 설치 도중 중단된 경우에도 프로필과 프로그램, 서비스 링크를 보존하고 [경로 표](../reference/paths-and-versions.md)에서 소유자를 확인합니다. 관리 표식이 있는 완전한 설치만 [교체 절차](upgrade.md)를 씁니다.

## 서비스가 보이지 않거나 반복 종료할 때

```sh
. "$PREFIX/etc/profile.d/start-services.sh"
sv status orca
ls -l "$SVDIR/orca/run" "$SVDIR/orca/log/run"
orca-ide-termux --version
orca-ide-termux status --json
```

- `unable to open supervise`는 관리자 기동 직후 잠시 나타날 수 있습니다. 몇 초 후 다시 상태를 확인합니다.
- 의도하지 않은 `down`은 `sv-enable orca`로 해제합니다. PID가 계속 바뀌면 [로그](check-server-logs.md)를 확인하고 `sv-disable orca`로 반복 기동을 멈춥니다.
- CLI가 실행되지 않으면 `type -a orca orca-ide-termux`로 경로를 확인합니다. 생성된 CLI가 깨져도 `$PREFIX/bin/orca-ide-termux`를 직접 사용할 수 있습니다.
- exit 3이면 같은 프로필의 다른 실행 여부를 확인합니다. 잠금 파일 삭제나 강제 종료 대신 기존 세션을 확인합니다. 준비 단계에서 버전이 맞지 않으면 검증된 [직전판](upgrade.md)으로 돌아갑니다.

## 생성된 CLI 경로만 깨졌을 때

패키지로 설치한 서버에서 `orca-ide-termux --version`은 성공하고 홈의 `orca`만 실패할 때 사용합니다. 생성된 파일이 남아 있다면 설치본의 Node로 셸과 Node 경로를 다시 맞춥니다.

```sh
root="$HOME/.local/share/orca-server"
node="$root/runtimes/node-$(cat "$root/orcad/.runtime-node")/bin/node"
env -u LD_PRELOAD -u LD_LIBRARY_PATH -u NODE_OPTIONS "$node" "$root/termux/termux-shim.js"
head -n 1 "$HOME/.config/orca/cli/bin/orca"
```

첫 줄은 `#!` 뒤에 Termux의 `$PREFIX/bin/sh` 절대경로가 나옵니다. 파일이 없으면 복구기가 새로 만들지 않습니다. 이 경우 명시적 실행기를 계속 사용하고 다음 서버 기동 뒤 다시 확인합니다.

## 서버가 ready인데 앱이 연결되지 않을 때

[주소를 다시 선택](network.md)하고 발급 화면의 실제 포트를 확인합니다. 기본 6768은 점유 시 바뀔 수 있습니다.

```sh
read -r -p '실제 포트: ' port
curl --noproxy '*' --max-time 5 -sS -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:$port/"
```

HTTP 응답은 포트가 열렸다는 단서입니다. 웹 화면이 없는 서버는 404를 줄 수도 있습니다. 다른 기기에서만 실패하면 Wi-Fi 단말 격리와 VPN, 광고 주소를 확인하고 [링크를 교체](get-mobile-pairing-link.md)합니다.
