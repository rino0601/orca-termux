# 터미널과 재부팅 후 자동 시작 켜기

[첫 설치](../tutorials/termux-orca-server.md)를 마친 기기에서 진행합니다. 먼저 Termux 세션이 열릴 때 서버가 시작되도록 설정합니다.

```sh
. "$PREFIX/etc/profile.d/start-services.sh"
sv-enable orca
sv status orca
```

`run: orca:`가 표시됩니다. 이미 실행 중이면 서버를 새로 띄우지 않습니다.

## Android 부팅 시 서비스 관리자 시작

Termux와 동일한 배포처의 [Termux:Boot](https://github.com/termux/termux-boot)를 설치하고 아이콘을 한 번 눌러 초기화합니다. Android 설정에서 필요한 백그라운드 실행과 자동 시작을 허용합니다.

```sh
src="$HOME/orca-termux/scripts/boot"
if [ -f "$PREFIX/lib/orca-termux/boot" ]; then src="$PREFIX/lib/orca-termux/boot"; fi
mkdir -p "$HOME/.termux/boot"
boot="$HOME/.termux/boot/20-orca-services"
cp -n "$src" "$boot"
cmp "$src" "$boot" && chmod 700 "$boot"
```

`cmp`가 차이를 표시하면 기존 파일을 검토하세요. 이 스크립트는 활성화된 모든 Termux 서비스를 시작합니다. 같은 역할의 부팅 파일이 이미 있다면 하나만 유지하세요.

## 확인

다음 실제 재부팅 때 잠금을 풀고 **Termux를 열기 전에** Orca 앱에서 재연결합니다. 이후 Termux에서 `sv status orca`와 `orca-ide-termux status --json`으로 가동 시간과 ready 상태를 확인합니다. 먼저 Termux를 열면 셸의 시작 동작이 결과에 섞입니다. 이 저장소의 격리 시험에는 기기 재부팅이 포함되지 않았습니다.

[자동 시작 끄기](disable-autostart.md) · [서비스 수명](../explanation/runit.md)
