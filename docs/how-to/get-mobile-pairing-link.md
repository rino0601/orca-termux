# 모바일 링크와 QR 다시 받기

서버가 ready인 상태에서 기기의 Termux를 엽니다. 이 저장소의 `orca-pair`는 실행 중인 서버에 요청합니다. [기존 설치의 동명 명령](../reference/paths-and-versions.md)은 동작이 다릅니다.

## 같은 기기에서 열기

```sh
orca-pair 127.0.0.1
```

QR과 링크가 표시됩니다. 터미널이 링크를 열지 못하면 다음 명령으로 Android에 전달합니다. 출력이나 클립보드 기록을 공유하지 마세요.

```sh
link=$(orca-ide-termux pair --mobile --address 127.0.0.1 --json |
    sed -nE 's/.*"pairingUrl":[[:space:]]*"(orca:\/\/[^"]+)".*/\1/p')
if [ -n "$link" ]; then
    am start -a android.intent.action.VIEW -d "$link"
fi
unset link
```

앱에서 연결 후 `orca-ide-termux pair devices`로 기기 목록을 확인합니다. 다른 전화에서 스캔하려면 [Wi-Fi 주소](network.md)를 사용합니다.

## 링크가 노출됐을 때

```sh
orca-pair --rotate 127.0.0.1
orca-ide-termux pair devices
```

미사용 링크를 교체해도 이미 연결한 기기는 남습니다. 알 수 없는 기기는 목록에서 ID를 확인하고 해당 ID만 입력해 해제합니다.

```sh
read -r -p '해제할 기기 ID: ' device
[ -n "$device" ] && orca-ide-termux pair revoke "$device"
orca-ide-termux pair devices
```
