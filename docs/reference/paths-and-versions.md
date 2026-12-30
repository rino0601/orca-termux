# 경로, 버전과 검증 범위

기준 환경은 Android ARM64, Termux 기본 패키지 경로 `$PREFIX=/data/data/com.termux/files/usr`, Linux ARM64 Orca 1.4.326입니다. 패키지는 `packaging/lib/`의 내부 설치 코드와 `packaging/runtime/`의 실행 파일을 함께 제공합니다.

| 경로 | 내용 |
| --- | --- |
| `$PREFIX/lib/orca-termux/` | deb에서 설치하는 내부 코드, 고정 버전과 SHA-256, 런타임 원본 및 부팅 파일 |
| `~/.local/share/orca-server` | 활성 배포본. `VERSION`에 릴리즈 정보가 있습니다. |
| `~/.local/share/orca-server.previous` | 직전 프로그램과 실행 스크립트 |
| `~/.local/share/orca-server/termux/` | 실행기, shim, 서비스 스크립트, 관리 표식 `managed`와 `deb` |
| `~/.local/share/orca-server/orcad/.runtime-node` | 번들 Node 디렉터리 이름의 해시 부분 |
| `~/.local/share/orca-server/orcad/.version` | ELF 변경 후 계산한 런타임 식별자 |
| `$PREFIX/bin/orca-ide-termux`, `orca-serve`, `orca-pair` | 활성 설치 아래 실행 파일로 향하는 링크 |
| `~/.config/orca/` | 프로필, 인증과 기기 연결 정보, 주소 설정, 패키지 표식 `.deb-profile` |
| `~/.config/orca/cli/bin/` | Orca가 생성하는 `orca`와 `orca-ide` |
| `$PREFIX/var/service/orca/` | runit의 `run`, `log/run`, 비활성 때의 `down` |
| `$PREFIX/var/log/sv/orca/current` | 서비스 표준 출력과 오류. 연결 정보 포함 가능 |
| `~/.config/orca/logs/` | `daemon.log`, `orcad.trace.ndjson` |
| `~/.termux/boot/20-orca-services` | 선택 설치하는 부팅 스크립트 |
| `$PREFIX/glibc/lib/ld-linux-aarch64.so.1` | glibc 동적 로더 |
| `.uv-cache/termux/`, `site/` | 문서용 CPython 3.13.18 환경과 Zensical 0.1.3 출력 |

## 기존 수동 설치와 패키지 설치

| 항목 | 조사한 기기 | pkg로 신규 설치 |
| --- | --- | --- |
| 배포 | 기기 전용 `orca-upgrade`가 최신판 다운로드와 서비스 재시작 처리 | deb에 고정한 원본을 받아 SHA-256을 확인하고 중지 상태에서 교체 |
| 실행 | `orca-ide-termux`와 홈의 `termux-shim.js` 사용 | 활성 릴리즈와 함께 실행기 및 shim 교체 |
| CLI 복구 | 두 shebang은 수동 수정. 업그레이드 생성 코드의 감시 기능은 운영 서비스에 미적용 | 설치 시 경로 갱신과 serve 중 파일 감시 포함 |
| 서비스 | runit `orca`가 `orca-serve` 실행. 주소 환경 변수, Wi-Fi 대기, 루프백 순 | 주소 파일과 `--refuse-public` 추가 |
| 페어링 | `orca-pair`가 서비스 로그에서 URL을 읽고 PNG 또는 텍스트 QR 표시 | CLI로 QR과 링크 직접 요청. PNG·재시작 옵션 없음 |

## 확인한 범위

실기기에서 기존 서비스의 실행과 ready 상태를 확인했습니다. 분리한 홈에서 공식 1.4.326 배포본 다운로드와 체크섬 검사, 로더 변경, 식별자 재계산, CLI 버전과 중지 상태 출력을 확인했습니다. 격리된 패키지 시험에서는 같은 원본으로 교체하고 제거한 뒤 프로필 보존을 확인했습니다.

임시 runit 환경에서는 모의 서버로 시작·중지와 로그 기록을 확인했습니다. CLI 재생성 감시와 주소 선택도 분리해서 시험했습니다. 새 기기의 전체 설치, 다른 버전으로 실제 업그레이드, 실제 재부팅 및 새 모바일 연결은 검증하지 않았습니다.
