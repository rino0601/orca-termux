# 설정을 보존하며 업그레이드하고 롤백하기

패키지로 설치한 기기에서 진행합니다. **기기의 Termux를 사용하세요.** 서버를 중지하면 원격 터미널도 끊깁니다. 기존 수동 설치와 다른 버전으로의 실제 전환은 [검증 범위](../reference/paths-and-versions.md)를 확인하세요.

## 1. 버전과 상태 기록

```sh
dpkg-query -W orca
orca-ide-termux --version
sv status orca
ls -l "$PREFIX/var/service/orca/down" 2>/dev/null || echo 'down 표시 없음'
df -h "$HOME"
```

현재 버전, 실행 여부와 자동 시작 여부를 기록합니다. [이전 deb 보관](apt.md)을 완료했는지 확인합니다. 공개 색인이 이미 갱신됐다면 이전 deb를 다시 받지 못할 수 있습니다. 이전 설치, 압축 파일, 새 설치와 프로필 백업을 함께 둘 공간을 확보합니다.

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

## 3. 후보 버전으로 업데이트

```sh
pkg update
apt-cache policy orca
```

등록한 공개 저장소가 후보의 출처이고 후보 버전이 설치된 버전보다 높은지 확인합니다.

```sh
pkg install orca
dpkg-query -W orca
orca-ide-termux --version
```

메타패키지까지 갱신하려면 위 설치 명령에 설치된 이름을 함께 적습니다. GitHub 구성에서는 `pkg install orca orca-github`를 실행합니다. 메타패키지에는 서버 파일이나 별도 설치 스크립트가 없습니다.

전체 패키지를 갱신하는 `pkg upgrade`도 Orca가 갱신 대상이면 먼저 같은 중지·백업 절차를 거칩니다. 프로그램 교체 시 직전 설치는 `~/.local/share/orca-server.previous`에 보존됩니다. 이 디렉터리를 직접 바꾸면 dpkg의 버전 기록과 어긋납니다.

기존에 자동 시작 중이었다면 다음을 실행합니다.

```sh
sv-enable orca
sv status orca
orca-ide-termux status --json
```

ready 상태와 앱 재연결, 기존 프로젝트를 확인합니다. 원래 비활성 상태라면 그대로 둡니다. 임시 실행은 `sv up orca`, 자동 시작을 유지한 일시 중지는 `sv-enable orca` 후 `sv down orca`를 사용합니다.

## 4. 실패 단계별 복구

- 설치 전 검사에서 멈췄다면 수동 설치나 바뀐 링크가 있는지 확인합니다. 소유권 표식을 임의로 만들지 마세요. 실행 중이었다면 2단계에서 중지한 뒤 3단계를 반복합니다.
- 압축 해제 후 설정 단계에서 실패했다면 `dpkg --audit`와 [로그](check-server-logs.md)를 확인합니다. 공식 배포본 다운로드와 해시·버전 검사는 프로그램 교체 전에 수행합니다. 네트워크와 여유 공간을 확인한 뒤 설정 대기 상태일 때만 `dpkg --configure orca`로 재시도합니다. 해시가 계속 다르면 중단하고 패키지 관리자에게 알립니다.
- 새 버전의 실행 오류라면 서비스를 다시 중지한 뒤 보관한 이전 deb로 되돌립니다. 아래 파일명은 예시입니다. 이전에 인증한 파일을 골라야 하며 그 버전의 공식 원본을 받을 네트워크 연결이 필요합니다.

```sh
sv-disable orca
sv status orca
```

중지 상태를 확인한 다음 진행합니다.

```sh
apt install --allow-downgrades "$HOME/orca-debs/orca_1.4.326-1_aarch64.deb"
dpkg-query -W orca
orca-ide-termux --version
```

이전 버전을 확인하고 3단계의 서비스 상태 복원을 따릅니다.

## 5. 프로필 호환 문제가 남을 때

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
