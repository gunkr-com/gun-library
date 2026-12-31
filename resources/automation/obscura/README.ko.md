# Obscura

[English](README.md) · [출처, 저자, 상태](meta.json)

## 무엇인가

Obscura는 에이전트와 데이터 수집을 위해 만든, 창이 없는 브라우저입니다. Chrome을 고친 것이 아니라 별도의 엔진입니다. JavaScript를 실행하고, 페이지를 HTML이나 텍스트, 링크로 돌려주며, 기존 Playwright와 Puppeteer 코드의 연결을 받습니다. MCP 서버도 들어 있습니다. 라이선스는 Apache License 2.0입니다.

## 왜 유용한가

에이전트 여럿이 동시에 일하면 저마다 브라우저가 필요한데, Chrome은 메모리를 많이 씁니다. Obscura는 내려받는 크기가 작고 Chrome도 Node.js도 필요 없어서 서버와 병렬 작업에 어울립니다. Cloudflare는 자사 브라우저 Kitesurf가 [Obscura에서 처음 영감을 얻었다](https://blog.cloudflare.com/kitesurf/)고 썼습니다.

아래에 적은 영상의 제작자는 위키백과 페이지 25개를 동시에 열어 보았습니다. Chrome은 메모리를 5.6GB 썼고, 렌더링이 없는 버전은 1GB보다 적게 썼습니다. 스크린샷을 찍을 수 있는 버전은 약 4.6GB를 썼고 훨씬 느렸습니다. 연결 방식이 서로 달랐으므로 대략적인 값으로 보세요.

## 언제 참고하나

페이지를 한꺼번에 많이 읽을 때, 또는 메모리가 적은 서버에서 브라우저가 필요할 때 열어 보세요. 로그인된 내 브라우저나 Chrome과 똑같은 화면이 필요하면 Chrome을 쓰세요. README도 일부 CSS와 웹 기능은 아직 다르다고 밝힙니다.

지금은 기본 다운로드에 렌더링이 들어 있고, 가벼운 버전은 이름에 `-no-render`가 붙습니다. 자동화를 숨기는 `-stealth` 버전도 있으니, 데이터를 모으기 전에 사이트 약관을 확인하세요.

## 어떻게 확인했나

2026-12-30에 README, MCP 안내, Cloudflare 글을 읽었습니다. 실행하지는 않았으며, 메모리 수치는 이 도구를 알게 된 [깃허브 트렌딩 소개 영상](https://www.youtube.com/watch?v=MHJD9Sz4ouc)에서 가져왔습니다.
