# 로그에서 실패 지점 찾기

서비스가 등록된 기기에서 실행합니다. 서버 출력에 페어링 정보가 있으므로 로그 원본이나 화면을 외부로 공유하지 마세요.

```sh
sv status orca
log="$PREFIX/var/log/sv/orca/current"
ls -l "$log" "$HOME/.config/orca/logs"
```

`run: log:`가 보이면 로그 수집기가 실행 중입니다. 활성 로그가 없으면 서비스의 `log/run` 링크와 권한을 확인합니다.

```sh
grep -iE 'error|failed|denied|not found|address already' "$log" |
    grep -viE 'pairing|orca://|token|secret' | tail -n 20
```

최근 시각과 반복되는 오류를 확인합니다. 이 필터가 비밀을 모두 가리지는 않습니다. 서버가 시작된 뒤에 발생한 문제는 다음 파일도 기기 안에서 확인합니다.

```sh
cd "$HOME/.config/orca/logs"
tail -n 10 daemon.log
tail -n 3 orcad.trace.ndjson | tail -c 1500
```

초기 실행 전에는 파일이 없을 수 있습니다. 같은 시각의 오류를 [진단 절차](diagnose-server-not-starting.md)와 대조합니다.
