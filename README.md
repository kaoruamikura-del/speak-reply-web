# Speak Influencer Email Reply System

Speakのインフルエンサーマーケティング運用ルールに沿った返信メール文を自動生成するシステムです。

## 🤖 AI生成モード

OpenAI APIを使用して、メールの文脈を分析し、自然な返信文を生成します。

### セットアップ

```bash
cd speak-reply-web
pip3 install -r requirements.txt

# APIキーを環境変数に設定
export OPENAI_API_KEY="あなたのAPIキー"
```

### 起動

```bash
python3 -m flask --app app.main run --debug
```

ブラウザで http://localhost:5000 を開く

> **Note**: API未設定の場合はテンプレートモードで動作します。

## CLI

```bash
python3 cli.py --email "メール本文" --sender "田中太郎"
```

## 運用ルール（必須）

AIは以下のルールを考慮して返信を生成します：

| ルール | 詳細 |
|--------|------|
| **Zoom必須** | 「必要に応じて」は禁止。Musubimeで予約 |
| **Musubime経由** | 構成案・初稿・URLなどの提出 |
| **投稿時間不指定** | 「伸びやすい時間に」と案内 |
| **日程変更はメール** | インフルエンサー側はMusubime変更不可 |
| **QR/URL** | 構成案クリックで確認可能と案内 |

## フェーズ分類（参考）

AIが判断に迷う場合のみ手動選択で使用：

- **P0: 初回依頼後の最初の返信**（3点確認：報酬、視聴者データ、コンテンツ案）
- **P1: 条件提示/交渉**
- **P2: コンテンツ内容すり合わせ**
- **P3: Musubimeログイン/基本情報入力**
- **P4: Zoom日程調整(Musubime内)**
- **P5: 構成案提出/修正**
- **P6: 初稿提出/修正**
- **P7: 公開前後**
- **P8: 納期遅延/体調不良**
- **P9: QR/URL確認依頼**
- **P10: リマインド**

## ディレクトリ構成

```
speak-reply-web/
├── app/              # Web UI (Flask)
├── core/
│   ├── analyzer.py   # メール解析
│   ├── generator.py  # テンプレート生成
│   └── ai_generator.py  # AI生成
├── rules/            # ガイドライン
├── tests/            # 自動テスト
└── cli.py            # CLI
```

## 🚀 クラウド公開 (Render) の詳細手順

24時間稼働のため、GitHub経由でRenderへ公開する手順は以下の通りです。

### 1. アップロードするファイル
`.gitignore` を作成済みですので、基本的にプロジェクトフォルダ内のものをそのままアップロードして問題ありません。
特に重要なファイル：
- `app/`, `core/`, `rules/`: アプリの本体
- `requirements.txt`: 起動に必要なライブラリ一覧
- `render.yaml`: Render用の自動設定ファイル

### 2. GitHubへの基本操作例
```bash
git init
git add .
git commit -m "Setup for Render deployment"
git branch -M main
git remote add origin [リポジトリのURL]
git push -u origin main
```

### 3. Renderでの環境設定
Renderの管理画面で「Environment Variables」を開き、以下の2つを必ず設定してください。
- `OPENAI_API_KEY`: 石川様のOpenAI APIキー
- `OPENAI_MODEL`: `gpt-4o-mini`

**注：`.env`ファイルはセキュリティのためアップロードしないでください。**
