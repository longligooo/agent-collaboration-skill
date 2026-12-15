<a name="top"></a>

<h1 align="center">Agent Collaboration Skill</h1>

<p align="center"><strong>チャット履歴をコピーせずに、Codex、Claude Code、Cursor の間で作業を引き継げます。</strong></p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.fr.md">Français</a> · <a href="README.ko.md">한국어</a> · <strong>日本語</strong>
</p>

<p align="center">
  <a href="#readme-quick-start">デモを実行</a> · <a href="#readme-installation">インストール</a> · <a href="#readme-validation">ベンチマーク</a> · <a href="#readme-reference">リファレンス</a>
</p>

エージェントはプロジェクト内の Markdown ファイルと JSON ファイルを共有して連携するため、専用のクラウドサービスは不要です。

<a name="readme-quick-start"></a>

## デモで引き継ぎの流れを確認する

レビュー担当がバグを見つけ、開発担当が修正しました。ところが、開発担当のセッションを再起動すると、受信箱には元の依頼が残っています。**同じ作業をもう一度行う必要があるでしょうか？**

Git と Python 3.9 以上があれば、次のデモをローカルで実行できます。一時プロジェクトで実際に回帰テストを行います。モデルや API キー、バックグラウンドサービスは不要です。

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

開発担当の `builder` はすでに返信しています。次は `lead` が修正内容をレビューする番です。スケジューラーは、モデルを呼び出す前に誰が対応すべきかを判断できます。

<a name="readme-installation"></a>

## 自分のプロジェクトで使う

1. **各ツールから [SKILL.md](SKILL.md) を参照できるようにします。** クローンしたディレクトリを、Codex なら `~/.agents/skills/agent-collaboration/`、Claude Code なら `~/.claude/skills/agent-collaboration/` にコピーするか、その場所にシンボリックリンクを作成します。Cursor では、プロジェクトルールに `SKILL.md` の絶対パスを記載します。詳しくは[ツール別の設定方法](references/tool-adapters.md)をご覧ください。
2. **2 つのセッションで同じプロジェクトを開きます。** どちらのセッションからも、ローカルの `.ai-collab/` を含む同じ作業ディレクトリを読み書きできるようにします。別々にクローンした場合、これらのファイルは自動で同期されません。
3. **参加者ごとに固定の名前を付けます。** まずは結果を確認しやすい小さな変更で、次のプロンプトを試してみましょう。

<a name="readme-tickets"></a>

**セッション 1 · lead**

> agent-collaboration を使ってください。あなたは調整役の lead です。ラベルの重複を取り除き、各ラベルが最初に現れた順序を保つための仕様書とチケット 1 件を作成してください。回帰テストも要件に含めてください。チケットを書き終えたら、そこで作業を止めてください。

チケットの内容を確認したら、同じセッションで続けます。

> label-order というスレッドを新規作成し、このチケットを builder に割り当てるメッセージを投稿してください。実装が終わったら、あなた自身でレビューしてください。製品のファイルは変更せず、コミットもしないでください。

**セッション 2 · builder**

> agent-collaboration を使ってください。あなたは開発担当の builder です。label-order スレッドを確認し、チケットと仕様書を読んで、依頼された変更を実装してテストしてください。変更内容とテスト結果を lead に送ってレビューを依頼してください。コミットはしないでください。

**lead** のセッションに戻り、`label-order` を開いて差分とテスト結果をチケットの要件と照らし合わせるよう依頼します。手動で進める場合も、スレッドの確認を短く促すだけで十分です。もう一方のチャットの回答をコピーする必要はありません。

<a name="readme-workflow"></a>

## 再起動後も何が残る？

| 確認したいこと | 確認方法 |
| --- | --- |
| 何を実装する約束だったか？ | [仕様書とチケット](references/tickets.md)に、受け入れ条件と決定事項が記録されています。 |
| レビューで何を指摘されたか？ | やり取りは毎回、変更不可の Markdown ファイルに記録されます。指摘ごとに固定の ID と根拠が残ります。 |
| 次は誰が対応するのか？ | 受信者ごとに JSON 形式の通知と処理済みメッセージの記録があります。 |
| このバージョンを受け入れてよいか？ | レビューと必須テストの結果を確認します。必要に応じて[コーディングタスク](references/coding-tasks.md)を使うと、検証記録と独立したレビューの結果を現在のバージョンにひも付けられます。 |

並行して進める作業はスレッドを分け、同じスレッド内では順番に投稿します。各受信者への通知は、その宛先の最新メッセージを指します。受信を確認しても、コードを承認したことにはなりません。

<a name="readme-validation"></a>

## ベンチマーク結果

Codex のサブエージェントで、小規模な Python タスクの引き継ぎを **計 54 回** 試しました。各グループは 9 種類のタスクを 3 回ずつ実施し、レビュー後は新しいセッションで実装しました。どちらもファイルに記録を残せます。

| 測定項目 | 共有ファイルのみ | スキル使用 |
| --- | ---: | ---: |
| 非公開テストをすべて通過した成果物 | 27/27 | 27/27 |
| 有効な反例で検出した既知の不具合 | 18/18 | 18/18 |
| 既存の挙動と決定事項を引き継いだ件数 | 9/9 | 9/9 |
| 書き込みをせずにスキップした重複通知 | 9/9 | 9/9 |
| 不足情報の再送依頼 | 0 | 0 |
| レビュー原本が変わらなかった件数¹ | 9/27 | 27/27 |

両グループとも **180 件のチェックをすべて通過** しました。セッションの起動は実験側で制御し、人の作業時間は測っていません。この範囲では成果物の品質に差は見られませんでした。

¹ 事後の確認では、共有ファイルのみの 2 バッチでレビューと納品報告が同じファイルにまとめられ、レビュー欄は残っていました。スキルは公開したレビューを個別に保存するため、納品後も原本を照合できます。

[実験方法と限界](benchmarks/README.md) · [試行ごとの記録](benchmarks/results/observations.json) · [表の数値を再計算する](benchmarks/score.py)

<a name="readme-automatic-multi-round-collaboration"></a>
<a name="readme-security-and-scope"></a>

## 引き継ぎを自動化するには

ファイルに書き込むだけでは、チャットは再開しません。まず手動で一通り試し、各ツールの権限を確認してから、[既存のセッションに通知を届ける方法](references/scoped-listeners.md)か、[無人でやり取りを進める方法](references/tool-adapters.md#automatic-wake-up-with-collabpy-watch)を選びます。共有ファイルに機密情報を書き込まないでください。メッセージを受け取っても、デプロイ、コミット、プッシュの権限は付与されません。

<a name="readme-reference"></a>

[具体例](references/examples.md) · [役割別ガイド](references/role-workflows.md) · [プロトコル](references/protocol.md) · [ファイル形式](references/artifact-format.md) · [MIT ライセンス](LICENSE)
