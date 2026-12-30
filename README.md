# Orca on Termux

Android ARM64 Termux에서 Orca 헤드리스 서버를 운영하고 휴대폰을 연결하는 한국어 안내서입니다. 사용자 설치는 **`pkg install orca`** 한 가지를 지원합니다. 저장소를 복제하거나 문서를 빌드할 필요가 없습니다.

1. [처음 설치하고 모바일 앱 연결하기](docs/tutorials/termux-orca-server.md)를 따라 `glibc-repo`를 활성화하고 공개키 지문을 확인한 뒤 [커뮤니티 APT 저장소](docs/how-to/apt.md)를 등록합니다. Termux 기본 저장소만으로는 설치할 수 없습니다.
2. 두 저장소를 등록한 뒤 `pkg update`로 색인을 받고 `apt-cache policy orca glibc`로 후보를 확인합니다. `pkg install orca`를 실행하면 APT가 glibc와 서비스 도구 등 필수 패키지를 함께 설치합니다. 기기에서 공식 배포본을 받으므로 GitHub에 연결할 수 있어야 합니다. 기존 수동 설치나 프로필이 감지되면 자동으로 인수하지 않습니다.
3. 서비스 시작과 연결을 확인한 뒤 [부팅 설정](docs/how-to/enable-autostart.md), [업데이트와 복구](docs/how-to/upgrade.md), [제거](docs/how-to/apt.md)를 참고하세요.

[문서 사이트](https://rino0601.github.io/orca-termux/) · [문서 목차](docs/index.md)

## 개발자용

[문서 빌드](docs/how-to/run-setup.md) · [로컬 APT 시험](docs/how-to/local-apt.md) · [패키지 배포와 키 관리](docs/how-to/publish.md)

`packaging/lib/`는 패키지 내부 설치 코드이고 `packaging/runtime/`은 기기에서 실행할 파일입니다. 패키지 변경은 정식 Release를 통해서만 공개됩니다.
