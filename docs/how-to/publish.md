# 공개 패키지 릴리즈와 서명 키 관리

GitHub Pages는 문서 루트와 `/apt/`, `/keys/`를 한 번에 배포합니다. 개발판은 [로컬 APT](local-apt.md)에서 시험합니다.

## 문서 배포

main 푸시 또는 Actions의 **Publish docs and Termux APT** 수동 실행은 Zensical 문서를 빌드합니다. 공개키와 두 서명, Release 본문, Packages 및 압축본, 색인의 모든 deb까지 공개 사이트에서 검증해 그대로 복원합니다. 패키지 빌드와 서명 작업은 건너뜁니다. 최초 Release 전의 1.4.326-1은 `packaging/bootstrap.sha256`의 일곱 해시도 대조합니다.

```sh
mise run pages
mise run verify-pages
```

첫 명령은 로컬 문서에 검증한 공개 파일을 합칩니다. 두 번째 명령은 배포된 사이트를 다시 검사합니다. 인터넷 연결, curl, gpgv, dpkg-deb와 문서 빌드 환경이 필요합니다. 복원에 실패하면 배포가 중단되고 직전 사이트가 유지됩니다. 네트워크와 서명, 공개 버전을 확인하세요. 빈 색인이나 로컬 개발판으로 대체하지 마세요.

공개 등록 파일의 원본은 `packaging/apt/orca.list`입니다. 두 배포 경로 모두 `mise/tasks/pages --assets`로 이를 사이트 루트에 복사합니다. 등록 파일을 바꿀 때는 허용 출처와 전용 키 경로를 검토하고 `sha256sum packaging/apt/orca.list`의 결과로 [설치 안내](apt.md)의 `list_sha256`을 갱신합니다. `sh packaging/test-apt.sh`로 공개 설정과 격리한 로컬 등록을 확인하세요. 로컬 설정은 공개하지 않습니다.

## 상류 버전 확인과 업데이트 PR

**Check upstream Orca**는 6시간마다 [stablyai/orca의 최신 정식 릴리즈](https://github.com/stablyai/orca/releases/latest)를 확인합니다. 예정 시각은 한국 시간 매일 03:17, 09:17, 15:17, 21:17입니다. GitHub의 실행 대기 시간에 따라 늦어질 수 있습니다. 수동 확인은 Actions에서 main을 선택하고 **Run workflow**를 누릅니다. `version`을 비우면 최신판을, `v1.4.327`처럼 지정하면 해당 정식 태그를 검사합니다.

로컬에서는 저장소 루트에서 다음 명령을 사용합니다. GitHub CLI 로그인, curl, Python 3.11 이상이 필요합니다. Termux는 [문서 빌드 환경](run-setup.md)의 Python을 사용합니다.

```sh
mise run test-upstream
mise run check-upstream
mise run check-upstream v1.4.327
```

`check-upstream`은 버전 파일을 바꾸지 않습니다. 새 버전이면 Linux ARM64 압축 파일을 임시로 받아 GitHub API의 공식 자산 SHA-256과 크기, 경로, 버전, ARM64 실행 파일과 Node 해시를 대조합니다. 같은 버전이나 구버전은 건너뜁니다. 같은 버전의 해시가 변경되거나 필요한 정보가 없으면 중단합니다.

직접 시험하려면 별도 작업 사본에서 아래 명령을 실행합니다. `update-upstream`도 버전을 생략할 수 있습니다. 검증 후 `packaging/release`의 버전과 해시를 갱신하고 개정 번호를 1로 초기화하며 두 control의 버전을 맞춥니다. 로컬 명령은 PR을 만들지 않습니다.

```sh
mise run update-upstream v1.4.327
mise run package
mise run test-package --inspect
mise run test-package
```

### 업데이트 PR 하나로 검토하기

Actions는 고정 브랜치 `automation/update-orca`와 `automated-update` 라벨을 사용합니다. 새 정식판이 검증되면 기존 PR에 버전별 커밋을 추가하고 제목·본문의 버전, 해시, 커밋 및 검증 실행 링크를 갱신합니다. 병합 뒤에는 다음 새 버전에서 새 PR을 엽니다. 커밋 이력을 그대로 보존하려면 일반 병합을 권장합니다. 병합 없이 닫은 PR은 자동으로 다시 열지 않습니다.

- **시험 고정** — 열린 PR에 `testing` 라벨을 붙이고 진행 중인 실행이 끝나면 HEAD를 확인합니다. 라벨을 제거하면 다음 예약 실행이나 버전을 비운 수동 실행부터 갱신합니다.
- **중간판 검증** — main보다 새롭고 열린 PR보다 낮은 태그를 수동 지정하면 ARM64 검증만 실행합니다. 열린 PR을 되돌리지 않습니다. 같은 버전은 건너뜁니다.
- **충돌 처리** — 브랜치 직접 푸시, 제목·본문 편집, 라벨 삭제, 중복 PR 또는 검증 중 상태 변경이 감지되면 갱신을 중단합니다. 시험 의견은 댓글로 남기세요. 푸시와 PR 갱신은 별개 작업이므로 중간 실패 시 브랜치 HEAD와 실행 기록을 대조한 뒤 관리자에게 복구를 요청하세요.

```sh
gh pr list --label automated-update --state all
git fetch origin main automation/update-orca
git log --format='%h %s%n%b' origin/main..origin/automation/update-orca
gh run list --workflow upstream.yml
```

각 커밋의 본문에 검증 실행 URL이 있습니다. 이전 버전은 해당 커밋의 `packaging/release`와 두 control을 확인합니다. PR 생성 전에 읽기 전용 ARM64 Linux 작업에서 두 deb 구성과 번들 Node·CLI 버전을 검증합니다. 쓰기 작업은 main과 상류 메타데이터를 재확인하고 세 파일만 변경합니다. 상류 코드를 실행하는 작업의 파일을 쓰기 작업으로 넘기지 않습니다.

`GITHUB_TOKEN`으로 생성한 PR은 후속 CI가 실행되지 않을 수 있습니다. 자동화 실행 로그와 세 파일의 변경을 확인하고, 병합 전에 Termux에서 격리 설치와 이전 버전 교체, 프로필 보존 및 서비스 준비 상태를 확인합니다. 자동 병합이나 자동 패키지 공개는 하지 않습니다.

## 패키지 공개

1. [공식 릴리즈](https://github.com/stablyai/orca/releases)의 Linux ARM64 원본과 체크섬을 대조합니다. 원본을 재배포하지 않습니다. `packaging/release`에 VERSION과 SHA256을 기록합니다. 같은 원본에서 설치기가 바뀌면 REVISION을 올립니다. 이전 공개 버전보다 커야 합니다. `packaging/orca/control`, `packaging/orca-github/control`의 `Version`도 모두 같은 `VERSION-REVISION`으로 맞춥니다. 불일치하면 빌드가 멈춥니다. 개발판만 임시 사본의 버전에 `~local.날짜시각`을 붙입니다.
2. `packaging/lib/install`은 postinst에서 불러오며 `packaging/runtime/`의 파일과 함께 `orca`에만 들어갑니다. `orca-github`는 관리 스크립트나 실행 파일 없이 의존성만 묶습니다. Termux에서 `mise run package`, `mise run test-package --inspect`, `mise run test-package`로 임시 홈 설치·교체·제거를 시험합니다. 승인한 변경을 main에 병합하고 문서 배포 완료를 확인합니다. 이때 공개 패키지는 바뀌지 않습니다.
3. main HEAD에 `orca-vVERSION-REVISION` 형식의 태그를 지정하고 GitHub의 정식 Release를 **Publish**합니다. 예를 들어 VERSION이 1.4.326이고 REVISION이 2라면 `orca-v1.4.326-2`입니다. 배포 검증이 끝날 때까지 main 이동과 후속 릴리즈를 피합니다.
4. **Orca release published**와 뒤따르는 **Publish docs and Termux APT**의 성공을 확인합니다. `mise run verify-pages`로 두 deb의 이름·버전·아키텍처와 서명된 색인 및 해시를 확인하고 Termux에서 `apt-get update`, `apt-cache policy orca orca-github`로 후보 버전을 확인합니다.

단순 태그 푸시, 초안, 사전 릴리즈는 서명 대상이 아닙니다. Release 알림은 키나 쓰기 권한이 없습니다. main에서 실행하는 후속 워크플로가 GitHub API로 공개 상태, 태그, 원래 실행의 커밋, main HEAD와 버전을 검증합니다. 검증한 main 커밋만 서명 작업에서 사용합니다. 전용 비밀 이름은 `ORCA_APT_RELEASE_KEY`입니다. `apt-signing`은 main만 허용하고 Pages 쓰기 및 OIDC 권한은 배포 작업에만 둡니다. 동일한 Pages 대기열에서 배포를 직렬화합니다.

공개 Release 버전이 사이트보다 앞서 있으면 일반 문서 배포를 멈춥니다. 실패한 Release 실행의 로그를 확인하고 해당 커밋이 여전히 main HEAD라면 실패한 후속 워크플로를 재실행합니다. 수동 문서 배포로 서명을 대신할 수 없습니다. 더 높은 새 버전이 필요하면 릴리즈 절차를 처음부터 반복합니다. 이전 버전은 색인에서 빠지므로 [업데이트 전 보관](apt.md)을 권장합니다.

## 전용 키 백업과 교체

현재 RSA 3072 키는 2029년 12월 28일 만료됩니다. [등록 안내의 지문](apt.md)과 `mise/tasks/sign`의 지문을 일치시킵니다. 개인키와 폐기 인증서는 저장소 밖의 소유자 전용 디렉터리와 암호화한 오프라인 백업에 보관합니다. 자동 서명용 개인키 파일은 별도 암호가 없으므로 파일 접근과 환경 권한을 제한합니다.

새 키를 준비할 때는 개인 작업용 키와 분리된 빈 GNUPGHOME을 사용합니다. 아래 명령은 키를 교체할 때만 실행합니다.

```sh
umask 077
export GNUPGHOME=$(mktemp -d "$HOME/orca-signing.XXXXXXXX")
gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'Orca Termux APT' rsa3072 sign 3y
gpg --fingerprint
gpg --armor --export-secret-keys > "$GNUPGHOME/backup.asc"
gpg --export > "$GNUPGHOME/new-public.gpg"
```

복원 검사는 현재 공개키와 저장소의 키를 대조합니다. 키를 바로 덮어쓰면 검사가 중단됩니다. 교체 전에는 기존 서명 검증용 키와 다음 릴리즈 서명용 키를 분리하는 전환 절차를 검토하고, 새 지문을 독립된 채널로 공지하세요. 기존 사용자는 새 공개키로 등록을 반복합니다. 유출 시 배포를 중지하고 환경 비밀을 제거한 뒤 폐기 인증서를 공지합니다.
