# 설정을 보존하며 업그레이드하고 롤백하기

1~2단계는 패키지와 소스 설치에 공통입니다. 3~4단계는 소스 설치 전용입니다. **기기의 Termux에서** 진행하세요. 서버를 중지하면 원격 터미널도 끊깁니다. 기존 수동 설치와 다른 버전으로의 실제 전환은 [검증 범위](../reference/paths-and-versions.md)를 확인하세요.

## 1. 버전과 상태 기록

```sh
orca-ide-termux --version
sv status orca
ls -l "$PREFIX/var/service/orca/down" 2>/dev/null || echo 'down 표시 없음'
df -h "$HOME"
```

현재 버전, 실행 여부와 자동 시작 여부를 기록합니다. [공식 릴리즈](https://github.com/stablyai/orca/releases)에서 Linux ARM64 서버와 체크섬이 함께 있는 대상 버전을 고릅니다. 이전 설치, 압축 파일, 새 설치와 프로필 백업을 함께 둘 공간을 확보합니다.

## 2. 중지와 백업

```sh
sv-disable orca
sv status orca
orca-ide-termux status --json
```

`down: orca:`와 `running: false`에 해당하는 값을 확인합니다. 별도로 실행한 서버가 살아 있으면 진행하지 않습니다.

```sh
umask 077
backup=$(mktemp -d "$HOME/orca-backup.XXXXXXXX")
printf '%s\n' "$backup"
tar -C "$HOME/.config" -czf "$backup/profile.tgz" orca &&
    tar -tzf "$backup/profile.tgz" >/dev/null
```

출력 경로를 기록합니다. 소켓 생략 안내 외에 오류가 있으면 진행하지 않습니다. 백업에는 인증 정보가 들어 있으므로 같은 기기의 개인 저장소에 보관합니다.

패키지 사용자는 여기서 [pkg 업데이트와 복구](apt.md)로 돌아갑니다.

## 3. 교체와 확인

```sh
cd "$HOME/orca-termux"
read -r -p '대상 버전(v 제외): ' version
bash scripts/install upgrade "$version"
orca-ide-termux --version
```

버전과 성공 메시지를 확인합니다. 설치기는 프로필을 유지하고 생성된 CLI 경로만 복구합니다. 직전 프로그램은 `~/.local/share/orca-server.previous`에 남습니다. 더 오래된 백업이 있으면 별도 경로가 출력됩니다. 오류가 나면 서비스를 켜기 전에 현재 버전과 백업 위치를 점검하세요.

기존에 자동 시작 중이었다면 다음을 실행합니다.

```sh
sv-enable orca
sv status orca
orca-ide-termux status --json
```

ready 상태와 앱 재연결, 기존 프로젝트를 확인합니다. 원래 비활성 상태라면 그대로 둡니다. 임시 실행은 `sv up orca`, 자동 시작을 유지한 일시 중지는 `sv-enable orca` 후 `sv down orca`를 사용합니다.

## 4. 새 버전에서만 문제가 날 때

```sh
cd "$HOME/orca-termux"
sv-disable orca
sv status orca
bash scripts/install rollback
orca-ide-termux --version
```

원래 버전이 보이면 3단계처럼 기존 서비스 상태를 복원합니다. 롤백은 현재판과 직전판을 맞바꿉니다. 반복하면 다시 새 버전이 됩니다.

프로필 형식까지 변경되어 이전판에서 열리지 않을 때만 아래 절차를 사용합니다. 백업 이후 설정과 연결은 복원본에 없습니다. 서버가 완전히 중지됐고 2단계의 `backup` 값이 맞는지 확인하세요.

```sh
sv-disable orca
tar -tzf "$backup/profile.tgz" >/dev/null &&
    mkdir "$backup/restore" &&
    tar -xzf "$backup/profile.tgz" -C "$backup/restore" &&
    mv "$HOME/.config/orca" "$backup/after-upgrade" &&
    mv "$backup/restore/orca" "$HOME/.config/orca"
```

마지막 이동이 실패하면 `after-upgrade`를 원래 위치로 되돌립니다. 복원 후 서비스 상태와 기기 목록을 다시 확인하고, 백업 이후 해제했던 기기가 복원됐다면 다시 [접근을 해제](get-mobile-pairing-link.md)합니다.
