# GitHub CLI 설치와 로그인

비공개 저장소 작업에 GitHub 인증이 필요할 때 사용합니다. 공개 Orca 배포본 설치에는 필요 없습니다. [GitHub 구성](apt.md)을 설치했다면 이미 gh가 있으므로 아래 세 번째 줄부터 실행합니다.

```sh
pkg update
pkg install gh
command -v gh
gh --version
gh auth login --hostname github.com --git-protocol https --web
```

`$PREFIX/bin/gh`와 버전이 표시됩니다. 브라우저에서 본인 계정과 요청 권한을 확인하고 기기 코드를 승인합니다. 코드는 공유하지 않습니다.

```sh
gh auth status --hostname github.com
```

로그인한 계정이 표시됩니다. Git에서도 인증을 사용할 때만 `gh auth setup-git`을 실행합니다.
