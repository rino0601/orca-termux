# 자동 시작 끄기

서버를 중지하면 연결이 끊어집니다. 작업을 저장하고 기기의 Termux에서 실행합니다.

## Orca만 계속 꺼 두기

```sh
. "$PREFIX/etc/profile.d/start-services.sh"
sv-disable orca
sv status orca
test -f "$SVDIR/orca/down"
```

`down: orca:`와 중지 표시 파일을 확인합니다. 설정과 페어링 기록은 남습니다. 다시 시작하려면 `sv-enable orca`를 사용합니다. 잠시만 멈출 때는 `sv down orca`와 `sv up orca`를 씁니다.

## 부팅 시 서비스 관리자 시작도 끄기

다른 Termux 서비스에도 영향을 줍니다. 이 저장소에서 복사한 파일만 부팅 디렉터리 밖으로 옮깁니다.

```sh
boot="$HOME/.termux/boot/20-orca-services"
src="$HOME/orca-termux/scripts/boot"
if [ -f "$PREFIX/lib/orca-termux/boot" ]; then src="$PREFIX/lib/orca-termux/boot"; fi
cmp "$src" "$boot" &&
    mv -n "$boot" "$HOME/.termux/20-orca-services.disabled"
test ! -e "$boot"
```

파일이 다르거나 대상이 이미 있으면 내용을 먼저 확인합니다. 부팅 파일 이동만으로 현재 실행 중인 서비스는 중지되지 않습니다.
