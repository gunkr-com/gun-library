# Gun Library

[English](README.md)

Gun Library는 AI와 소프트웨어 개발에 참고할 만한 자료를 한 사람이 영어와 한국어로 모으는 곳입니다. 자료마다 원본 링크를 걸고, 무엇인지, 왜 유용한지, 언제 참고하면 좋은지를 몇 문장으로 설명합니다.

- **찾기:** [주제](#주제)를 고르거나, [묶음](collections/README.ko.md)을 열거나, [명령줄에서 검색](#검색)합니다.
- **추가하기:** [기여 안내](CONTRIBUTING.ko.md)를 따르거나 [이슈로 제안](https://github.com/gunkr-com/gun-library/issues/new?template=suggest-resource.yml)합니다.

0.1.0 버전은 뼈대만 갖추고 자료 0개로 시작합니다. 지금 몇 개가 있는지는 [자료 목록](resources/README.ko.md)에서 언제든 볼 수 있습니다.

## 주제

모든 자료는 한 주제에 속합니다.

| 주제 | 담는 내용 |
| --- | --- |
| [AI 모델](resources/ai-models/README.ko.md) | 언어, 이미지, 음성, 영상 모델과 그 능력, 한계, 평가를 다룹니다. |
| [AI 에이전트](resources/ai-agents/README.ko.md) | 계획을 세우고 도구를 쓰는 에이전트의 설계와 여러 에이전트의 협업을 다룹니다. |
| [스킬](resources/skills/README.ko.md) | 에이전트에게 한 가지 일을 가르치는, 다시 쓸 수 있는 지침과 절차를 다룹니다. |
| [플러그인과 MCP](resources/plugins-mcp/README.ko.md) | AI를 다른 시스템과 이어 주는 플러그인, 커넥터, MCP(Model Context Protocol) 서버를 다룹니다. |
| [컨텍스트와 메모리](resources/context-memory/README.ko.md) | 모델에게 무엇을 보여 줄지 고르는 방법과 세션이 바뀌어도 지식을 이어 가는 방법을 다룹니다. |
| [프롬프트 엔지니어링](resources/prompt-engineering/README.ko.md) | 모델에게 줄 지시를 쓰고 시험하고 다듬는 방법을 다룹니다. |
| [개발](resources/development/README.ko.md) | AI를 활용한 코딩, 테스트, 리뷰, 설계를 비롯한 소프트웨어 개발 방법을 다룹니다. |
| [자동화](resources/automation/README.ko.md) | 사람이 거의 지켜보지 않아도 돌아가는 워크플로, 예약 작업, 스크립트를 다룹니다. |
| [음성과 오디오](resources/voice-audio/README.ko.md) | 음성 인식, 음성 합성, 음성 인터페이스, 음악과 소리를 다룹니다. |
| [지식 관리](resources/knowledge-management/README.ko.md) | 메모를 남기고 문서를 정리하고 다시 찾는 방법을 다룹니다. |
| [연구](resources/research/README.ko.md) | 다른 한 주제에만 넣기 어려운 논문, 벤치마크, 데이터셋, 연구 방법을 다룹니다. |
| [도구와 웹사이트](resources/tools-websites/README.ko.md) | 다른 한 주제에만 넣기 어려운 유용한 앱, 서비스, 웹사이트를 다룹니다. |
| [사람과 채널](resources/people-channels/README.ko.md) | 꾸준히 살펴볼 만한 사람, 뉴스레터, 팟캐스트, 채널을 다룹니다. |

## 종류, 태그, 상태

**종류**는 자료가 어떤 형태인지 나타냅니다. 자료마다 정해진 목록에서 하나만 고릅니다. 고를 수 있는 값은 `article`, `paper`, `documentation`, `repository`, `skill`, `plugin`, `tool`, `model`, `website`, `video`, `course`, `review`, `person`, `channel`입니다.

**태그**는 자료가 무엇에 관한 것인지 나타냅니다. 여러 개를 붙일 수 있고, `long-context`처럼 소문자 kebab-case로 누구나 새로 만들 수 있습니다. 종류 이름은 태그로 쓸 수 없습니다.

**상태**는 자료를 어디까지 확인했는지 나타냅니다. 옆에 적힌 날짜는 마지막으로 확인한 날입니다.

| 상태 | 뜻 |
| --- | --- |
| 담아 둠 (`listed`) | 담아 두었고 아직 읽지 않았습니다. |
| 읽음 (`read`) | 읽었습니다. |
| 써 봄 (`tried`) | 직접 써 보았습니다. |
| 권하지 않음 (`outdated`) | 더는 권하지 않습니다. |

전체 정의는 [catalog/taxonomy.json](catalog/taxonomy.json)에 있습니다.

## 명령줄

Python 3.9 이상이 필요합니다. 그 밖에 설치할 것은 없습니다.

```sh
git clone https://github.com/gunkr-com/gun-library.git
cd gun-library
python3 scripts/library.py check
```

### 검색

두 언어의 제목, 요약, 태그와 저자에서 찾습니다. 입력한 낱말이 모두 맞는 자료만 나옵니다.

```sh
python3 scripts/library.py search agent memory
python3 scripts/library.py search 에이전트
python3 scripts/library.py search --topic ai-agents --status tried
python3 scripts/library.py search memory --type article --json
```

자료가 없는 동안에는 `0 resources found.`라고 답하고, `--json`을 붙이면 `[]`를 출력합니다.

### 다른 명령

| 명령 | 하는 일 |
| --- | --- |
| `python3 scripts/library.py build` | 자료 파일을 읽어 목록과 색인을 다시 씁니다. |
| `python3 scripts/library.py check` | 문제를 모두 찾아 알리고 아무것도 바꾸지 않습니다. |
| `python3 scripts/library.py check --online` | 모든 자료의 원본 주소가 열리는지도 확인합니다. |
| `python3 scripts/library.py --help` | 모든 명령을 보여 줍니다. |

`new`와 `new-collection` 명령은 [기여 안내](CONTRIBUTING.ko.md)에서 설명합니다.

## AI 에이전트를 위한 안내

[catalog/index.json](catalog/index.json)을 먼저 읽으세요. 자료를 찾는 데 필요한 내용이 이 파일 하나에 모두 있으므로 폴더를 돌아다닐 필요가 없습니다.

- `topics`, `types`, `statuses`에는 각 id와 두 언어로 된 이름과 뜻이 있습니다.
- `resources`에는 모든 자료가 있습니다. 자료마다 `id`, `topic`, `type`, `title`, `url`, `authors`, `tags`, `summary`, `status`, `last_checked`, `added`가 있고, `title`과 `summary`는 `en`과 `ko`로 나뉩니다.
- `collections`에는 모든 묶음이 있습니다. 묶음의 `resources`에는 자료 id가 들어 있습니다.
- `pages.en`과 `pages.ko`는 저장소 최상위 폴더를 기준으로 한 본문 경로입니다.

원본을 인용할 때는 `url`을 쓰세요. 자료를 근거로 삼기 전에 `status`와 `last_checked`를 확인하고, `outdated`인 자료는 추천하지 마세요. `resources`가 비어 있으면 아직 제공할 자료가 없다는 뜻입니다.

## 저장소 구조

| 경로 | 내용 |
| --- | --- |
| [resources/](resources/README.ko.md) | 주제마다 폴더가 하나 있고, 그 안에 자료마다 폴더가 하나 있습니다. |
| [collections/](collections/README.ko.md) | 자료를 한 가지 목적에 맞춰 모은 목록입니다. |
| [catalog/taxonomy.json](catalog/taxonomy.json) | 주제, 종류, 상태의 정의이며 손으로 고칩니다. |
| [catalog/index.json](catalog/index.json) | 라이브러리 전체를 담은 파일이며 `build`가 만듭니다. |
| [templates/](templates/) | 새 자료나 묶음을 시작할 때 쓰는 파일입니다. |
| [scripts/library.py](scripts/library.py) | 명령줄 도구입니다. |
| [tests/](tests/) | 도구를 확인하는 시험입니다. |

자료 폴더에는 사실을 적는 `meta.json`, 영어 본문 `README.md`, 한국어 본문 `README.ko.md`가 있습니다. 라이브러리 자체의 변경은 [변경 이력](CHANGELOG.ko.md)에 남깁니다.

## 권리

이 저장소에는 직접 쓴 짧은 메모와 링크만 둡니다. 원문은 만든 사람의 것이며 여기에 복제하지 않습니다. [MIT License](LICENSE)는 이 저장소의 코드와 메모에만 적용됩니다.

여기에 실린 자료를 만든 분이 삭제나 수정을 원하시면 [이슈를 열어](https://github.com/gunkr-com/gun-library/issues/new) 알려 주세요.
