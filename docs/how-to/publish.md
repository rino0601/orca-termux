# 패키지 릴리즈와 서명 키 관리

저장소 관리자가 GitHub Pages의 배포 방식을 GitHub Actions로 설정한 상태에서 진행합니다.

## 릴리즈 준비

1. [공식 릴리즈](https://github.com/stablyai/orca/releases)의 대상 태그에서 Linux ARM64 원본과 체크섬을 각각 받고 SHA-256을 대조합니다. 원본은 저장소나 Pages에 올리지 않습니다.
2. `packaging/release`의 VERSION과 SHA256을 함께 갱신합니다. 원본 버전이 바뀌면 REVISION을 1로, 같은 버전의 설치 스크립트·의존성이 바뀌면 이전 값보다 크게 설정합니다. 문서만 바뀌면 그대로 둡니다.
3. ARM64 Termux에 문서 빌드 도구와 설치 의존성을 준비하고 아래 검사를 실행합니다. 시험은 임시 홈에 deb를 풀고 모의 서비스 상태에서 유지관리 스크립트를 호출합니다. 실제 기기 설치와 다른 버전 간 전환은 별도 시험입니다.

```sh
mise run package
mise run test-package
mise run pages
```

`mise run pages`는 문서와 고정 버전의 deb를 함께 다시 만들고 `site/apt`에 pool과 색인을, `site/keys`에 공개키를 둡니다. Python 3, dpkg-deb, GNU coreutils가 필요하며 Termux에서는 문서 빌드용 Python을 사용합니다. 기존 버전 전체를 보존하는 저장소가 아니므로 업데이트 전에 인증된 이전 deb를 `apt download orca`로 따로 보관합니다.

## 배포

검토한 변경을 main에 푸시하거나 Actions의 **Publish docs and Termux APT**에서 main을 선택해 실행합니다. `apt-signing` 환경의 허용 브랜치는 main으로 제한합니다. 워크플로와 배포 스크립트 변경은 서명 권한에 영향을 주므로 병합 전에 검토합니다. 서명 단계만 환경 비밀을 받고 별도 배포 작업이 Pages 쓰기와 OIDC 권한을 사용합니다.

```sh
mise run verify-pages
```

문서, 공개키, InRelease와 Release.gpg, 두 Packages 색인과 deb를 내려받아 검사합니다. gpgv가 필요합니다. 실패하면 공개 버전과 실행 로그를 비교하고 원인을 수정한 뒤 재배포합니다.

## 전용 키 백업과 교체

현재 RSA 3072 키는 2029년 12월 28일 만료됩니다. [등록 안내의 지문](apt.md)과 `mise/tasks/sign`의 지문을 일치시킵니다. 개인키와 폐기 인증서는 저장소 밖의 소유자 전용 디렉터리와 암호화한 오프라인 백업에 보관합니다. 자동 서명용 개인키 파일은 별도 암호가 없으므로 파일 접근과 환경 권한을 제한합니다.

새 키를 준비할 때는 개인 작업용 키와 분리된 빈 GNUPGHOME을 사용합니다. 아래 명령은 키를 교체할 때만 실행합니다.

```sh
umask 077
export GNUPGHOME=$(mktemp -d "$HOME/orca-signing.XXXXXXXX")
gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'Orca Termux APT' rsa3072 sign 3y
gpg --fingerprint
gpg --armor --export-secret-keys > "$GNUPGHOME/backup.asc"
gpg --export > keys/orca.gpg
gh secret set ORCA_APT_KEY --env apt-signing < "$GNUPGHOME/backup.asc"
```

배포를 잠시 보류하고 새 지문을 독립 채널로 공지한 뒤 공개키, 서명 태스크와 문서를 함께 배포합니다. 기존 사용자는 지문을 대조하고 등록 절차를 반복합니다. 유출 시 배포 중지, 환경 비밀 제거, 폐기 인증서 공지와 재등록을 진행합니다. 새 키를 신뢰하기 전에는 업데이트하지 않습니다.
