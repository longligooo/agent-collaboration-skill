<a name="top"></a>

<h1 align="center">Agent Collaboration Skill</h1>

<p align="center"><strong>讓 Codex、Claude Code 和 Cursor 接手彼此的開發與審查工作，省去來回複製對話紀錄的麻煩。</strong></p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <strong>繁體中文</strong> · <a href="README.fr.md">Français</a> · <a href="README.ko.md">한국어</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="#readme-quick-start">執行範例</a> · <a href="#readme-installation">安裝</a> · <a href="#readme-validation">實測結果</a> · <a href="#readme-reference">參考資料</a>
</p>

<a name="readme-quick-start"></a>

## 先試一次工作交接

審查者發現了問題。開發者修好後重新啟動工作階段，卻又看見原本的任務。**該重做一次，還是等對方審查？**

請在本機使用 Git 和 Python 3.9 以上版本執行下列範例。範例會在暫存專案中實際修正一個錯誤並執行迴歸測試，無須使用模型、API 金鑰或背景服務。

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

開發者已經回覆過這則訊息，接下來輪到協調者審查。排程器在喚醒模型之前，就能判斷該由誰接手。

這項技能透過共用的 Markdown 檔案記錄工作進度，並用 JSON 檔案通知各參與者接手。

<a name="readme-installation"></a>

## 在自己的專案中使用

1. **讓工具找到 [SKILL.md](SKILL.md)**。將剛複製下來的資料夾放到 Codex 的 `~/.agents/skills/agent-collaboration/` 或 Claude Code 的 `~/.claude/skills/agent-collaboration/`，也可以在該處建立指向原資料夾的符號連結。使用 Cursor 時，請在專案規則中指定技能的絕對路徑。詳見[各工具的設定方式](references/tool-adapters.md)。
2. **在兩個工作階段開啟同一個專案**。兩邊都必須能讀寫同一個工作目錄中的檔案，包括本機的 `.ai-collab/` 目錄。分別複製兩份儲存庫，這些檔案不會自動同步。
3. **為每位參與者指定固定的名稱**。選一項容易驗證的小任務，試試下列提示詞。

<a name="readme-tickets"></a>

**工作階段 1 · 協調者 lead**

> 請使用 agent-collaboration。你是協調者 lead。請為「移除重複的標籤，並保留標籤首次出現的順序」撰寫一份規格和一張工作單。請在工作單中要求開發者提供迴歸測試。寫完工作單後先停下來。

確認工作單內容後，在同一個工作階段繼續。

> 請把這張工作單指派給 builder。建立名為 label-order 的討論串，並在其中發布指派訊息。等 builder 完成後，請你親自審查成果。請勿修改產品檔案，也不要執行 git commit。

**工作階段 2 · 開發者 builder**

> 請使用 agent-collaboration。你是 builder。請查看 label-order 討論串，閱讀工作單和規格，完成指派的修改並執行測試。請把變更內容和測試結果交給 lead 審查。請勿執行 git commit。

回到 **lead** 的工作階段，請它查看 `label-order`，對照工作單檢查程式碼差異和測試結果。手動交接時，簡短提醒對方查看討論串即可，無須複製另一段對話的回覆。

<a name="readme-workflow"></a>

## 重新啟動工作階段後，還能查到什麼？

| 想確認的事 | 可以查閱的紀錄 |
| --- | --- |
| 當初約定要交付什麼？ | [規格和工作單](references/tickets.md)記載了決策與驗收標準。 |
| 上一輪審查發現了哪些問題？ | 每一輪都有獨立的 Markdown 紀錄，發布後無法修改。每個問題都有固定編號，方便跨回合追蹤佐證資料與修正進度。 |
| 接下來輪到誰？ | 每位收件者都有各自的 JSON 通知和已處理的訊息紀錄。 |
| 這個版本可以驗收嗎？ | 請核對審查結果與必要的測試結果。若啟用[程式開發任務](references/coding-tasks.md)功能，還能檢查佐證資料與獨立審查結果是否仍適用於目前版本。 |

同時進行多項工作時，請分別建立討論串，並在每個討論串內依序發布訊息。每位收件者的通知只指向最新一輪的訊息。確認收件不代表程式碼已通過審查。

<a name="readme-validation"></a>

## 實測結果

我們使用 Codex 子代理完成 **54 次小型 Python 任務交接**。兩組都能自由留下檔案，每組 9 個任務各跑 3 次。審查結束後，改由新的工作階段接手實作。

| 觀測項目 | 一般共用檔案 | 使用 Skill |
| --- | ---: | ---: |
| 交付成果通過所有隱藏測試 | 27/27 | 27/27 |
| 以有效反例找出的預埋缺陷 | 18/18 | 18/18 |
| 接手後保留既有行為並落實新決定 | 9/9 | 9/9 |
| 略過重複通知且未寫入檔案 | 9/9 | 9/9 |
| 要求補送缺漏資訊的次數 | 0 | 0 |
| 審查原始檔案未變動¹ | 9/27 | 27/27 |

兩組各通過 **180 項檢查**。實驗統一安排喚醒，未測量真人操作時間。這批任務未顯示交付品質差異。

¹ 事後查核發現，一般組有兩批將審查與交付寫入同一個檔案，仍保留審查段落。Skill 組會分開儲存每次正式審查，交付後仍能驗證原始檔案。

[實驗方法與限制](benchmarks/README.md) · [每次實驗的觀測紀錄](benchmarks/results/observations.json) · [重新計算表格的指令碼](benchmarks/score.py)

<a name="readme-automatic-multi-round-collaboration"></a>
<a name="readme-security-and-scope"></a>

## 需要自動交接時

光是寫入檔案並不會喚醒對話。建議先手動完成一次交接，再視需求選擇[將通知傳送到現有的工作階段](references/scoped-listeners.md)或[無人值守協作](references/tool-adapters.md#automatic-wake-up-with-collabpy-watch)。啟用前請檢查各工具的權限。請勿將金鑰等機密資訊寫入共用檔案。收到訊息不代表已獲授權執行部署、提交或推送。

<a name="readme-reference"></a>

[協作範例](references/examples.md) · [角色分工](references/role-workflows.md) · [協作協定](references/protocol.md) · [檔案格式](references/artifact-format.md) · [MIT 授權條款](LICENSE)
