# 같은 Wi-Fi의 다른 휴대폰 연결하기

서버와 휴대폰을 신뢰할 수 있는 같은 네트워크에 연결합니다. 공유기에서 단말 간 통신이 허용되어야 합니다.

## 지금 연결하기

서버 기기의 Android Wi-Fi 상세 화면에서 현재 IPv4 주소를 봅니다. 휴대폰에서 접근할 수 있는 서버 주소를 입력합니다.

```sh
read -r -p '서버의 Wi-Fi IPv4: ' ip
[ -n "$ip" ] && orca-pair --rotate "$ip"
```

출력의 주소와 실제 포트를 확인하고 다른 휴대폰의 Orca 앱으로 QR을 스캔합니다. `orca-ide-termux pair devices`에서 새 기기를 확인합니다. 이 과정은 서버를 재시작하지 않습니다.

## 다음 시작에도 맞는 주소 사용하기

고정 주소를 계속 쓸 경우 위에서 확인한 값을 저장합니다.

```sh
[ -n "$ip" ] && printf '%s\n' "$ip" > "$HOME/.config/orca/pairing-address"
```

주소가 자주 바뀌면 동일한 배포처의 [Termux:API 앱](https://github.com/termux/termux-api)을 설치하고 Android에서 필요한 위치·근처 기기 권한과 위치 서비스를 확인합니다.

```sh
pkg install termux-api
timeout 5 termux-wifi-connectioninfo
```

실제 `ip`가 나올 때만 아래 명령으로 파일을 비워 자동 탐색을 선택합니다.

```sh
: > "$HOME/.config/orca/pairing-address"
```

변경은 다음 기동부터 적용됩니다. 지금 적용하려면 작업을 저장하고 기기에서 `sv restart orca`를 실행합니다. ready 상태를 확인한 후 실제 IP로 다시 페어링합니다. 실패 시 [주소 선택 순서](../reference/cli-and-serve.md)를 확인하세요. 같은 기기로 돌아갈 때는 파일에 `127.0.0.1`을 씁니다. 광고 주소만 바꿔서는 [LAN 접근](../explanation/mobile-pairing-network.md)이 차단되지 않습니다.
