# 명령과 옵션

기준 버전은 Linux ARM64 서버 1.4.326입니다. [저장소 등록](../how-to/apt.md)을 마친 Termux에서 사용합니다.

## 패키지와 CLI 명령

| 명령 | 동작 |
| --- | --- |
| `apt-cache policy orca` | 설치 버전과 후보 버전, 출처를 표시합니다. |
| `pkg install orca` | 처음 설치하거나 후보 버전으로 갱신합니다. |
| `pkg install orca-github` | 메타패키지 배포 후 서버와 gh, git, openssh를 설치합니다. |
| `dpkg --configure orca` | 설정 단계가 실패한 패키지를 다시 구성합니다. |
| `pkg uninstall orca` | 패키지 관리 대상만 제거하고 프로필을 보존합니다. |
| `orca-ide-termux --version` | 활성 설치의 버전을 표시합니다. |
| `orca-ide-termux status --json` | `result.app.running`, `result.runtime.state`, `result.runtime.reachable` 등을 반환합니다. |
| `orca-serve` | runit에서 호출하는 포그라운드 서버입니다. |
| `orca-pair [--rotate] [주소]` | 모바일 QR과 링크를 요청합니다. 주소를 생략하면 Orca가 자동 선택합니다. |
| `orca-ide-termux pair devices` | 연결한 기기를 열거합니다. |
| `orca-ide-termux pair revoke ID` | 지정한 기기의 권한을 해제합니다. |

교체와 제거는 관리 표식, `down` 파일과 runit의 중지 상태를 확인합니다. 설치 직후 서비스는 비활성 상태입니다.

## 서비스와 네트워크

| 항목 | 의미 |
| --- | --- |
| `sv status orca` | 실행 PID와 지속 시간, 로그 수집기 상태 |
| `sv up orca`, `sv down orca`, `sv restart orca` | 현재 감독 세션의 시작, 중지, 재시작 |
| `sv-enable orca`, `sv-disable orca` | 중지 표시를 지우고 시작하거나 표시를 만들고 중지 |
| `serve --mobile-pairing` | 시작할 때 모바일용 페어링 제공 |
| `serve --pairing-address HOST` | 앱에 전달할 주소 |
| `serve --bind IP` | 수신 인터페이스 고정. 저장소 실행기는 생략 |
| `serve --refuse-public` | 공인 출발지 차단. 저장소 실행기가 명시 |
| `serve --port N` | 고정 포트. 생략 시 6768부터 탐색 |
| `pair --mobile --address HOST` | 실행 중인 서버에 모바일 연결 정보 요청 |
| `pair --rotate`, `pair --json` | 미사용 링크 교체, JSON 출력 |

`orca-serve`는 자신의 환경 변수 `ORCA_PAIRING_ADDRESS`, 비어 있지 않은 `~/.config/orca/pairing-address`, Termux:API의 Wi-Fi IPv4, `127.0.0.1` 순으로 주소를 고릅니다. API 명령이 있으면 최대 30회 시도하며 회당 제한은 2초, 실패 후 대기는 1초입니다. 로그인 셸의 변수 변경은 기존 runit 프로세스에 전달되지 않습니다. `orca-pair`는 이 파일을 읽지 않습니다.

전체 옵션은 `orca-ide-termux serve --help`와 `orca-ide-termux pair --help`에서 확인할 수 있습니다.
