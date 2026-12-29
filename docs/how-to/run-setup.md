# 문서 사이트 빌드하기

Android ARM64 Termux에서 이 저장소를 받은 뒤 실행합니다. Orca 서버 설치와 독립적인 작업입니다.

```sh
pkg install mise uv glibc-repo
pkg update
pkg install glibc gcc-libs-glibc patchelf-glibc
cd "$HOME/orca-termux"
mise run build
test -s site/index.html
```

처음에는 도구와 Python, 잠긴 문서 패키지를 내려받습니다. 설정 신뢰를 요청하면 `mise/config.toml`과 `mise/tasks/build`를 검토한 뒤 신뢰합니다. 성공하면 `No issues found`와 빌드 시간이 표시됩니다. 변경 후 같은 명령을 반복합니다.

Termux용 uv는 `.uv-cache/termux`에 별도 Python과 가상환경을 둡니다. [glibc 실행 경로](../explanation/termux-glibc.md)를 바꾸는 대상은 이 복사본입니다. 일반 Linux에서는 기존 `uv run zensical build`를 실행합니다.

## 기여자용 검사와 구분

일반 Linux에서 `mise run setup`은 개발 의존성을 설치하고 [Git 훅](../explanation/hook-command.md)을 덮어씁니다. `mise run check`는 설정, 전체 훅, 문서 빌드를 검사합니다. Termux에서는 두 태스크가 Bash의 `/usr/bin/env` 경로와 Linux용 uv·prek을 사용하므로 별도 호환 설정이 필요합니다. 문서 열람용 빌드에는 두 태스크를 실행할 필요가 없습니다.
