<a name="top"></a>

<h1 align="center">Agent Collaboration Skill</h1>

<p align="center"><strong>대화 기록을 복사할 필요 없이 Codex, Claude Code, Cursor 간에 개발과 코드 리뷰를 이어 가세요.</strong></p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.fr.md">Français</a> · <strong>한국어</strong> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="#readme-quick-start">예제 실행</a> · <a href="#readme-installation">설치</a> · <a href="#readme-validation">측정 결과</a> · <a href="#readme-reference">참고 자료</a>
</p>

<a name="readme-quick-start"></a>

## 작업을 주고받는 과정 살펴보기

리뷰어가 발견한 버그를 개발자가 고쳤습니다. 그런데 개발자 세션을 다시 시작하니 처음에 받은 작업 요청이 또 보입니다. **같은 작업을 다시 해야 할까요, 아니면 리뷰를 기다리면 될까요?**

Git과 Python 3.9 이상이 설치된 환경에서 아래 예제를 실행해 보세요. 예제는 임시 프로젝트에서 실제로 버그를 수정하고 회귀 테스트를 실행합니다. 모델이나 API 키, 백그라운드 서비스는 필요 없습니다.

```sh
git clone https://github.com/longligooo/agent-collaboration-skill.git agent-collaboration
cd agent-collaboration
python benchmarks/demo.py
```

```text
lead -> scout      NEW
scout -> builder   NEW
builder restarts   DUPLICATE
lead inbox         NEW REVIEW
```

개발자는 이미 요청에 답했습니다. 이제 조정자가 리뷰할 차례입니다. 스케줄러는 모델을 호출하기 전에 누구 차례인지 확인할 수 있습니다.

이 스킬은 공유 Markdown 파일에 작업 내역을 남기고 JSON 파일로 각 참여자에게 새 작업을 알립니다.

<a name="readme-installation"></a>

## 내 프로젝트에서 사용하기

1. **도구가 [SKILL.md](SKILL.md)를 찾을 수 있도록 설정하세요.** 복제한 폴더를 Codex에서는 `~/.agents/skills/agent-collaboration/`에, Claude Code에서는 `~/.claude/skills/agent-collaboration/`에 복사하거나 심볼릭 링크로 연결하세요. Cursor에서는 프로젝트 규칙에 스킬의 절대 경로를 지정하세요. 자세한 내용은 [도구별 설정](references/tool-adapters.md)을 참고하세요.
2. **두 세션에서 같은 프로젝트를 여세요.** 두 세션 모두 로컬 `.ai-collab/` 디렉터리를 포함해 같은 작업 디렉터리의 파일을 읽고 쓸 수 있어야 합니다. 저장소를 따로 복제하면 이 파일들이 자동으로 동기화되지 않습니다.
3. **참여자마다 고정된 이름을 지정하세요.** 결과를 확인하기 쉬운 작은 작업으로 다음 프롬프트를 시도해 보세요.

<a name="readme-tickets"></a>

**세션 1 · 조정자 lead**

> agent-collaboration을 사용해 주세요. 당신은 조정자 lead입니다. 레이블이 처음 나온 순서를 유지하면서 중복을 제거하는 작업에 대해 명세서와 작업 티켓 한 건을 작성해 주세요. 티켓에 회귀 테스트를 필수 요건으로 넣어 주세요. 티켓을 작성한 뒤에는 멈춰 주세요.

티켓 내용을 확인한 다음 같은 세션에서 이어서 요청하세요.

> 이 티켓을 builder에게 배정해 주세요. label-order라는 새 스레드를 만들고 거기에 배정 내용을 게시해 주세요. 작업이 끝나면 결과를 직접 리뷰해 주세요. 제품 파일을 수정하거나 커밋하지 마세요.

**세션 2 · 개발자 builder**

> agent-collaboration을 사용해 주세요. 당신은 builder입니다. label-order 스레드를 확인하고 티켓과 명세서를 읽은 다음, 맡은 변경 사항을 구현하고 테스트해 주세요. lead가 리뷰할 수 있도록 변경 내역과 테스트 결과를 보내 주세요. 커밋하지 마세요.

**lead** 세션으로 돌아가서 `label-order` 스레드를 확인하고 코드 변경 내역과 테스트 결과가 티켓의 요구 사항에 맞는지 검토해 달라고 하세요. 수동으로 진행할 때는 스레드를 확인해 달라는 짧은 요청이면 충분합니다. 다른 세션의 답변을 복사할 필요가 없습니다.

<a name="readme-workflow"></a>

## 세션을 다시 시작해도 어떤 기록이 남나요?

| 궁금한 점 | 확인할 기록 |
| --- | --- |
| 무엇을 만들기로 했나요? | [명세서와 티켓](references/tickets.md)에 결정 사항과 인수 기준이 남습니다. |
| 지난 리뷰에서 어떤 문제가 발견됐나요? | 각 라운드의 Markdown 기록은 게시 후 변경할 수 없습니다. 문제마다 고유한 ID가 있어 여러 라운드에 걸쳐 근거와 수정 내역을 추적할 수 있습니다. |
| 다음은 누구 차례인가요? | 수신자별 JSON 알림과 각자 처리한 메시지 기록을 확인하세요. |
| 이 버전을 승인해도 될까요? | 리뷰 결과와 필수 테스트 결과를 확인하세요. [코딩 작업](references/coding-tasks.md) 기능을 사용하면 검증 자료와 독립적인 리뷰가 현재 버전에도 유효한지 확인할 수 있습니다. |

병렬로 진행하는 작업은 스레드를 나누고, 한 스레드 안에서는 순서대로 게시하세요. 수신자별 알림은 가장 최근 라운드만 가리킵니다. 메시지 수신을 확인해도 코드가 승인되지는 않습니다.

<a name="readme-validation"></a>

## 측정 결과

Codex 하위 에이전트로 작은 Python 작업을 **총 54회** 인계했습니다. 각 그룹에서 9개 과제를 세 번씩 수행했고, 리뷰가 끝나면 새 세션에서 구현을 맡았습니다. 두 그룹 모두 파일로 기록을 남길 수 있었습니다.

| 측정 항목 | 일반 파일 공유 | 스킬 사용 |
| --- | ---: | ---: |
| 숨겨진 검사를 모두 통과한 결과물 | 27/27 | 27/27 |
| 유효한 반례로 찾아낸 결함 | 18/18 | 18/18 |
| 기존 동작과 결정 사항을 유지한 작업 재개 | 9/9 | 9/9 |
| 파일을 쓰지 않고 건너뛴 중복 알림 | 9/9 | 9/9 |
| 누락된 정보의 재전달 요청 | 0 | 0 |
| 리뷰 원본 파일이 그대로 유지된 건수¹ | 9/27 | 27/27 |

두 그룹 모두 **180개 검사를 전부 통과**했습니다. 실험에서 세션을 직접 깨웠고 사람의 작업 시간은 측정하지 않았습니다. 이 과제에서는 결과물의 품질 차이가 나타나지 않았습니다.

¹ 사후 확인 결과 일반 파일 공유 그룹의 두 배치는 리뷰와 완료 보고를 한 파일에 합쳤고 리뷰 내용은 남아 있었습니다. 스킬은 게시한 리뷰를 별도 파일에 보관하므로 작업 후에도 원본을 대조할 수 있습니다.

[실험 방법과 한계](benchmarks/README.md) · [실험별 관측 기록](benchmarks/results/observations.json) · [결과표 재계산 스크립트](benchmarks/score.py)

<a name="readme-automatic-multi-round-collaboration"></a>
<a name="readme-security-and-scope"></a>

## 작업을 자동으로 넘기려면

파일을 쓰는 것만으로는 대화 세션이 깨어나지 않습니다. 먼저 수동으로 진행해 본 뒤 [기존 세션에 알림 보내기](references/scoped-listeners.md)와 [무인 협업](references/tool-adapters.md#automatic-wake-up-with-collabpy-watch) 중 필요한 방식을 선택하세요. 자동화하기 전에 각 도구의 권한을 확인하세요. 공유 파일에 비밀 키 등 민감한 정보를 적지 마세요. 메시지를 받았다고 해서 배포, 커밋, 푸시 권한이 생기지는 않습니다.

<a name="readme-reference"></a>

[협업 예제](references/examples.md) · [역할 안내](references/role-workflows.md) · [협업 프로토콜](references/protocol.md) · [파일 형식](references/artifact-format.md) · [MIT 라이선스](LICENSE)
