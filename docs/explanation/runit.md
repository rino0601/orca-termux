# runit과 Android의 서비스 수명

[termux-services](https://github.com/termux/termux-services)는 서비스 디렉터리를 감시합니다. `orca`의 `run`은 `exec`로 서버 프로세스가 됩니다. 따라서 감독자가 계속 추적하는 PID가 실제 서버에 대응합니다. 별도의 `log/run`은 표준 출력과 오류를 `svlogd`로 보냅니다.

감독자가 살아 있고 서비스가 활성 상태라면 종료된 서버를 다시 시작합니다. 시작 오류가 계속되면 재시도도 계속됩니다. 셸을 열 때마다 서버를 실행할 필요가 없으며 `sv status`의 실행 시간과 [로그](../how-to/check-server-logs.md)로 반복 종료를 구별할 수 있습니다.

`sv down`은 현재 감독자에게 중지를 요청합니다. `sv-disable`은 다음 감독자도 중지 상태로 시작하도록 `down` 파일까지 남깁니다. 설치기가 교체 전에 두 상태를 모두 확인하는 이유입니다.

Android가 Termux 프로세스 전체를 종료하면 감독자도 사라집니다. [Termux:Boot](https://github.com/termux/termux-boot)는 부팅 후 서비스 관리자를 시작할 기회를 제공합니다. 제조사의 절전 정책, 앱 강제 중지와 잠금 상태가 실행에 영향을 줄 수 있으므로 [실제 재부팅 확인](../how-to/enable-autostart.md)이 필요합니다.
