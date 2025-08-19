# Chat Memory System 🧠

## 概要
階層化された会話記憶システム。短期記憶から長期記憶までを自動管理し、AI会話システムでの継続的な文脈の維持を実現します。

## 🌟 主要機能
- **4階層記憶システム**: shortMemories → midMemories → longMemories → totalMemories
- **総合記憶統合**: 短期・中期・長期記憶を統合した包括的な要約を自動作成
- **自動要約処理**: AI による会話ログの自動要約
- **日付ベース記憶管理**: 日付変更時の自動記憶移行
- **長期記憶保持**: 1-2年分（最大52件）の長期コンテキスト保持
- **効率的な容量管理**: 自動的な古いデータ削除

## 📁 ファイル構成
```
chat_memory_system/
├── memory.py                    # メイン記憶処理システム
├── openai_chat.py              # AI API通信モジュール
├── test_memory.py              # pytestテストスイート
├── run_memory_tests.py         # スタンドアロンテストランナー
├── dashboard_server.py         # ダッシュボードサーバー
├── session_store_dashboard.html # ダッシュボードHTML
├── usage_example.py            # 使用例とサンプルコード
├── requirements.txt            # 本番用依存関係
├── requirements_test.txt       # テスト用依存関係
├── MEMORY_SYSTEM_GUIDE.md      # 詳細技術仕様書
├── MEMORY_QUICK_START.md       # クイックスタートガイド
├── MEMORY_ARCHITECTURE.md     # システムアーキテクチャ
├── MEMORY_CHANGELOG.md        # 変更履歴
└── README.md                  # このファイル
```

## 🚀 クイックスタート

### 1. インストール
```bash
# 基本パッケージのインストール
pip install -r requirements.txt

# テスト用パッケージも含める場合
pip install -r requirements_test.txt
```

### 2. テスト実行
```bash
# スタンドアロンテスト（依存関係最小）
python run_memory_tests.py

# pytestテスト（詳細レポート）
pytest test_memory.py -v
```

### 3. ダッシュボード起動
```bash
# ダッシュボードサーバー起動
python dashboard_server.py

# ブラウザでアクセス
# http://localhost:8000
```

### 4. 基本的な使用方法
```python
from memory import process_conversation_memory, check_and_handle_date_change
from openai_chat import chat_req
from openai import AsyncOpenAI

# AIクライアント初期化
a_client = AsyncOpenAI(
    base_url="http://localhost:11434/v1",  # Ollama使用時
    api_key="your-api-key"
)

# 日付変更チェックと記憶処理
await check_and_handle_date_change(
    client_id="user123",
    session_store=session_store,
    session_store_lock=lock,
    chat_req=chat_req,
    a_client=a_client,
    current_date="2025-08-13"
)

# 会話記憶の処理
await process_conversation_memory(
    client_id="user123",
    session_store=session_store,
    session_store_lock=lock,
    chat_req=chat_req,
    a_client=a_client
)
```

## 📊 記憶システムの階層構造

```
┌─────────────────┐    日次要約    ┌─────────────────┐    週次要約    ┌─────────────────┐
│  shortMemories  │ ──────────────→ │   midMemories   │ ─────────────→ │  longMemories   │
│   (1日の要約)    │                │   (1週間要約)   │               │  (長期統合要約)  │
│    400文字       │                │    400文字      │               │    600文字       │
└─────────────────┘                └─────────────────┘               └─────────────────┘
                                            │
                                            ▼
                               ┌─────────────────────┐
                               │      longLog        │
                               │   (長期ログ保存)     │
                               │   最大52件(1年分)    │
                               └─────────────────────┘
```

## 🔧 システム要件
- Python 3.7+
- asyncio対応
- AI API（OpenAI/Ollama等）
- FastAPI（ダッシュボード用）

## 📚 ドキュメント
- [技術仕様書](MEMORY_SYSTEM_GUIDE.md) - 詳細な技術仕様とAPI
- [クイックスタート](MEMORY_QUICK_START.md) - 初心者向けガイド
- [アーキテクチャ](MEMORY_ARCHITECTURE.md) - システム設計と性能特性
- [変更履歴](MEMORY_CHANGELOG.md) - バージョン履歴

## 🧪 テスト
全11テストが実装済み：
- ✅ 基本的な記憶機能
- ✅ 日付変更処理
- ✅ AI要約統合
- ✅ エラーハンドリング
- ✅ longLog容量管理
- ✅ 境界値テスト

## 📈 最新の変更（2025-08-13）
- longLogの保持期間を52件（約1年）に延長
- 要約後のlongLogクリアを廃止
- より長期的なコンテキスト保持を実現
- ダッシュボード機能追加

## 🤝 貢献
このプロジェクトへの貢献は歓迎します。バグ報告、機能提案、プルリクエストをお待ちしています。

## 📄 ライセンス
MITライセンス

---
*AIによる会話記憶システム - より良いAI体験のために* 🚀
