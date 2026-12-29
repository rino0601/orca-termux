# Orca on Termux

Android ARM64 기기에서 Orca 헤드리스 서버를 설치하고 휴대폰을 연결하는 한국어 안내서와 실행 스크립트입니다. 서버 설치에는 문서 빌드 도구가 필요 없습니다.
[서명된 APT 저장소에서 pkg install orca로 설치하기](docs/how-to/apt.md) · [배포 사이트](https://rino0601.github.io/orca-termux/)

아래는 소스에서 직접 설치하는 방법입니다.

1. [처음 설치하고 연결하기](docs/tutorials/termux-orca-server.md)에서 패키지, 배포본 검증, 서비스 시작과 모바일 연결을 차례로 진행합니다.
2. [재부팅 후 시작](docs/how-to/enable-autostart.md), [페어링](docs/how-to/get-mobile-pairing-link.md), [업그레이드와 복구](docs/how-to/upgrade.md)는 필요할 때 진행합니다.
3. [문서 목차](docs/index.md)에서 진단 절차와 경로, 동작 원리를 찾을 수 있습니다.

[설치 스크립트](scripts/install)는 새 설치 시 기존 프로필이나 서비스가 있으면 멈춥니다. 기존 수동 설치에 덮어쓰지 마세요. [시험 범위와 기존 설치의 차이](docs/reference/paths-and-versions.md)를 먼저 확인하세요.

문서를 수정한 뒤에는 [빌드 준비](docs/how-to/run-setup.md)를 마치고 저장소 루트에서 `mise run build`를 실행합니다. 결과는 `site/index.html`입니다.
