# 会話メモリシステム クイックスタートガイド

## 📚 システム概要

この会話メモリシステムは、長期間の会話を効率的に記憶・管理する4層構造のメモリシステムです。

```
🔄 リアルタイム → 📝 短期記憶 → 📋 中期記憶 → 🗃️ 長期記憶 → 🧠 総合記憶
   (全会話)      (1日)      (1週間)      (数週間〜)     (全期間統合)
```

## 🚀 クイックスタート

### 1. システムは自動で動作します

**app_writer.py** で会話が追加されると、自動的にメモリ処理が実行されます：

```python
# 会話ログの追加（自動）
session_store[client_id]["long_conversation_logs"]["very_long_log"].extend(new_logs)

# メモリ処理の実行（自動）
await process_conversation_memory(client_id, session_store, ...)
```

### 2. メモリの確認方法

#### ダッシュボードで確認
- `session_store_dashboard.html` をブラウザで開く
- リアルタイムで各層のメモリ内容を確認可能

#### プログラムで確認
```python
# 短期記憶（今日の要約）
short_memory = session_store[client_id]["memory_store"]["shortMemories"]

# 中期記憶（今週の要約）
mid_memory = session_store[client_id]["memory_store"]["midMemories"]

# 長期記憶（長期統合要約）
long_memory = session_store[client_id]["memory_store"]["longMemories"]

# 総合記憶（全期間統合要約）
total_memory = session_store[client_id]["memory_store"]["totalMemories"]
```

## 🏗️ メモリ構造の仕組み

### 階層的メモリフロー

```
1️⃣ 【会話発生】
   ↓ 全ての会話が記録
   very_long_log に蓄積

2️⃣ 【50件ごとに要約】
   ↓ AI が400文字に要約
   shortMemories に保存

3️⃣ 【日付変更時】
   ↓ 前日の shortMemories を移動
   midLog に追加（最大7個）

4️⃣ 【週次処理（7個超過時）】
   ↓ midMemories を longLog に移動
   ↓ longLog 全体を600文字に要約
   longMemories に保存してクリア
```

### データ保存場所

```python
session_store[client_id] = {
    "memory_store": {
        "shortMemories": "今日の要約...",    # 📝 1日分
        "midMemories": "今週の要約...",      # 📋 1週間分  
        "longMemories": "長期統合要約..."    # 🗃️ 数週間分
    },
    "long_conversation_logs": {
        "very_long_log": [...],  # 🔄 全会話ログ
        "midLog": [...],         # 📋 日次要約の蓄積
        "longLog": [...]         # 🗃️ 週次要約の蓄積
    }
}
```

## ⚙️ カスタマイズ設定

### 基本パラメータの変更

**memory.py** 内で調整可能：

```python
# 抽出する会話数
MAX_EXTRACT_LOGS = 50          # デフォルト: 50件

# 中期記憶の保持日数
MAX_MIDLOG_ENTRIES = 7         # デフォルト: 7日

# 要約文字数
SHORT_SUMMARY_LENGTH = 400     # 短期: 400文字
LONG_SUMMARY_LENGTH = 600      # 長期: 600文字
```

### 手動での日付変更テスト

```python
# 特定の日付を指定してテスト
await process_conversation_memory(
    client_id="test_user",
    session_store=session_store,
    session_store_lock=session_store_lock,
    chat_req=chat_req,
    a_client=a_client,
    current_date="2025-08-14"  # 🗓️ 明示的に指定
)
```

## 📊 監視・デバッグ

### ログ出力の確認

システムは動作状況を自動でログ出力します：

```bash
# 日付変更の検出
デバッグ: 日付変更を検出 - 旧日付: 2025-08-12, 新日付: 2025-08-13

# 要約の保存
midLogの要約をmidMemoriesに保存: [2025-08-13 15:30:00] 今日は...
longLogの要約をlongMemoriesに保存: [2025-08-13 15:30:00] 今週は...

# ログの抽出
デバッグ: very_long_logから50件のログを抽出してテキストに変換しました
```

### メモリ使用量の確認

```python
def check_memory_usage(client_id, session_store):
    """簡単なメモリ使用量チェック"""
    data = session_store.get(client_id, {})
    
    # 各層の文字数
    short_len = len(data.get("memory_store", {}).get("shortMemories", ""))
    mid_len = len(data.get("memory_store", {}).get("midMemories", ""))
    long_len = len(data.get("memory_store", {}).get("longMemories", ""))
    
    # ログ数
    very_long_count = len(data.get("long_conversation_logs", {}).get("very_long_log", []))
    mid_count = len(data.get("long_conversation_logs", {}).get("midLog", []))
    long_count = len(data.get("long_conversation_logs", {}).get("longLog", []))
    
    print(f"""
    📊 メモリ使用状況 - {client_id}
    ────────────────────────────────
    📝 短期記憶: {short_len} 文字
    📋 中期記憶: {mid_len} 文字  
    🗃️ 長期記憶: {long_len} 文字
    
    🔄 全会話数: {very_long_count} 件
    📋 中期ログ: {mid_count} 個
    🗃️ 長期ログ: {long_count} 個
    """)
```

## 🧪 テスト機能

### テストの実行

```bash
# 全機能テスト（推奨）
python run_memory_tests.py

# pytest使用（要インストール）
pip install -r requirements_test.txt
pytest test_memory.py -v
```

### テスト項目

✅ ログのテキスト変換  
✅ 最新ログの抽出  
✅ 日付変更の検出  
✅ オーバーフロー処理  
✅ AI要約の生成  

## 🔧 トラブルシューティング

### よくある問題

#### ❌ `'str' object has no attribute 'append'`
**原因**: `very_long_log` が文字列で初期化されている  
**解決**: 自動修復機能で配列に変換されます

#### ❌ メモリが更新されない
**確認点**:
- `last_activity` が更新されているか
- AI API が正常に応答しているか
- 日付形式が正しいか (YYYY-MM-DD)

#### ❌ 処理が遅い
**対策**:
- 非同期処理により他の処理はブロックされません
- ログ数を50件に制限済み
- 要約処理はロック外で実行

## 📈 パフォーマンス

### 処理時間の目安

| 処理内容 | 実行時間 | 備考 |
|----------|----------|------|
| ログ抽出 | < 0.1秒 | 50件まで |
| 要約生成 | 1-3秒 | AI API依存 |
| 日付変更処理 | 2-5秒 | 要約2回実行 |

### メモリ効率

- **短期記憶**: ~400文字 (約800bytes)
- **中期記憶**: ~400文字 (約800bytes)  
- **長期記憶**: ~600文字 (約1.2KB)
- **ログ**: クライアント当たり数MB〜数十MB

## 🔮 応用例

### 1. チャットボット

```python
# ユーザーの学習進捗を長期記憶
long_memory = session_store[user_id]["memory_store"]["longMemories"]
if "Python学習" in long_memory:
    # 継続学習のサポート
    continue_python_learning()
```

### 2. 顧客サポート

```python
# 過去の問い合わせ履歴を参照
past_issues = session_store[customer_id]["memory_store"]["midMemories"]
recommend_solution(past_issues)
```

### 3. プロジェクト管理

```python
# 長期プロジェクトの進捗管理
project_context = session_store[project_id]["memory_store"]["longMemories"]
generate_status_report(project_context)
```

## 📚 詳細ドキュメント

さらに詳しい情報は以下を参照：

- **MEMORY_SYSTEM_GUIDE.md**: 完全な技術仕様
- **TEST_MEMORY_README.md**: テスト詳細ガイド  
- **memory.py**: 実装コード
- **run_memory_tests.py**: テストコード

---

## 🎯 まとめ

このメモリシステムは **完全自動** で動作し、長期間の会話を効率的に管理します。

**主な特徴**:
- 🔄 **自動処理**: 設定不要で即座に利用開始
- 📊 **階層管理**: 情報の段階的圧縮で効率的
- 🛡️ **安全設計**: エラー耐性とデータ保護
- 📱 **簡単監視**: ダッシュボードとログで状況確認
- ⚡ **高性能**: 非同期処理で応答性維持

**始めるには**: 既存のapp_writer.pyで自動的に動作開始！ 📈
