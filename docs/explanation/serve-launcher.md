# 실행기와 호환 코드의 역할

설치 때 선택한 Node의 디렉터리 이름에는 릴리즈에 따라 달라지는 해시가 들어갑니다. `orca-ide-termux`는 실행할 때마다 `.runtime-node`를 읽습니다. 이전 릴리즈로 돌아가면 같은 링크가 이전 Node와 shim을 함께 선택합니다.

실행기는 Android용 `LD_PRELOAD`와 `LD_LIBRARY_PATH`를 자식 프로세스 환경에서 제거합니다. glibc용 CA 인증서 경로를 기본값으로 두고 `ELECTRON_RUN_AS_NODE=1`, `ORCA_SERVE_RUNTIME=orcad`로 번들 CLI를 실행합니다. `NODE_OPTIONS`의 `--require`가 CLI보다 먼저 `termux-shim.js`를 불러옵니다.

## 하드 링크가 거절되는 경우

일부 Android 환경에서는 `fs.linkSync`가 EACCES나 EPERM을 반환합니다. shim은 이 두 오류에만 대체 동작을 적용합니다. 일반 파일은 대상이 이미 있으면 실패하는 복사를 사용하고, 소켓과 디렉터리는 대상이 없는지 확인한 뒤 이름을 바꿉니다. 복사본은 원본과 inode를 공유하지 않습니다. 이름 변경은 원본 경로가 사라지며 검사와 변경 사이의 경쟁 가능성도 남습니다.

## 자동 생성 CLI의 복구

Orca는 시작할 때 홈 아래의 CLI를 다시 쓸 수 있습니다. 생성된 `#!/usr/bin/env sh`가 Termux에서 실패하거나 옛 Node 경로가 남을 수 있습니다. `repairCli`는 알려진 형식의 일반 파일만 대상으로 합니다. 설치 직후 직접 실행할 때는 셸과 Node 경로를 고치고, serve 중에는 `fs.watch`로 다시 생성된 셸 경로를 고칩니다. 파일이 교체됐는지 확인한 뒤 임시 파일을 이동합니다.

감시가 실패해도 [명시적 실행기](../reference/cli-and-serve.md)를 사용할 수 있습니다. [기존 기기](../reference/paths-and-versions.md)의 수동 수정 상태와 새 설치의 감시 동작은 구별됩니다.
