# Orca on Termux

Android ARM64 기기 한 대를 Orca 서버로 쓰고, 같은 기기 또는 같은 Wi-Fi의 휴대폰에서 작업합니다.

**[처음부터 pkg로 설치하고 모바일 앱 연결하기](tutorials/termux-orca-server.md)**

사용자 설치는 `glibc-repo`와 [서명된 커뮤니티 저장소](how-to/apt.md)를 등록하고 색인을 갱신한 뒤 `pkg install orca`로 진행합니다. 공개판 1.4.326-1에는 기본 구성만 있습니다. 후속 Release에서 제공할 [GitHub 구성](how-to/apt.md)도 확인하세요.

처음에는 같은 기기의 앱으로 연결합니다. 연결 후 다른 기기를 추가하거나 재부팅 시 시작하도록 설정할 수 있습니다.

## 운영과 복구

- [모바일 링크와 QR 다시 받기](how-to/get-mobile-pairing-link.md) · [다른 기기에서 연결하기](how-to/network.md)
- [자동 시작 켜기](how-to/enable-autostart.md) · [자동 시작 끄기](how-to/disable-autostart.md)
- [패키지 업데이트와 복구](how-to/upgrade.md) · [로그 확인](how-to/check-server-logs.md) · [시작 실패 진단](how-to/diagnose-server-not-starting.md)
- [GitHub CLI 설치와 로그인](how-to/install-gh.md) · [패키지 제거](how-to/apt.md)

## 값과 동작 원리

- **레퍼런스** — [명령과 옵션](reference/cli-and-serve.md) · [경로, 버전과 검증 범위](reference/paths-and-versions.md)
- **설명** — [Bionic과 glibc](explanation/termux-glibc.md) · [실행기와 shim](explanation/serve-launcher.md) · [네트워크 노출](explanation/mobile-pairing-network.md) · [runit과 Android](explanation/runit.md)
- **개발자용** — [문서 빌드](how-to/run-setup.md) · [Diátaxis](explanation/diataxis.md) · [Git 훅의 실행 경로](explanation/hook-command.md) · [로컬 APT 시험](how-to/local-apt.md) · [패키지 배포와 키 관리](how-to/publish.md)
