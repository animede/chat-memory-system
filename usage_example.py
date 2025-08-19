#!/usr/bin/env python3
"""
Chat Memory System 使用例

このファイルは、Chat Memory Systemの基本的な使用方法を示しています。
"""

import asyncio
from typing import Dict, Any
from openai_chat import chat_req
from memory import process_conversation_memory, check_and_handle_date_change
from openai import AsyncOpenAI

# サンプルセッションストア
sample_session_store = {
    "user123": {
        "last_activity": "2025-08-12 10:00:00",
        "memory_store": {
            "shortMemories": "",
            "midMemories": "",
            "longMemories": "",
            "totalMemories": ""
        },
        "long_conversation_logs": {
            "very_long_log": [
                {"role": "user", "content": "こんにちは", "timestamp": "2025-08-13 09:00:00"},
                {"role": "assistant", "content": "こんにちは！今日はどのようなお手伝いができますか？", "timestamp": "2025-08-13 09:00:01"},
                {"role": "user", "content": "メモリシステムについて教えて", "timestamp": "2025-08-13 09:01:00"},
                {"role": "assistant", "content": "メモリシステムは会話の記憶を管理するシステムです。", "timestamp": "2025-08-13 09:01:01"}
            ],
            "midLog": [],
            "longLog": []
        }
    }
}

async def main():
    """メイン実行関数"""
    print("🧠 Chat Memory System 使用例")
    print("=" * 50)
    
    # 1. AIクライアントの初期化（実際の使用時は適切なAPIキーを設定）
    try:
        # Ollama を使用する場合（ローカル）
        a_client = AsyncOpenAI(
            base_url="http://localhost:11434/v1",
            api_key="ollama"  # Ollamaではダミーキー
        )
        print("✅ AIクライアント初期化完了")
    except Exception as e:
        print(f"❌ AIクライアント初期化エラー: {e}")
        return

    # 2. セッションストアロックの初期化
    session_store_lock = asyncio.Lock()
    
    # 3. 現在の日付
    current_date = "2025-08-13"
    client_id = "user123"
    
    print(f"\n📅 処理日付: {current_date}")
    print(f"👤 クライアントID: {client_id}")
    
    # 4. 日付変更チェックと記憶処理
    print("\n🔄 日付変更チェック処理を実行中...")
    try:
        await check_and_handle_date_change(
            client_id=client_id,
            session_store=sample_session_store,
            session_store_lock=session_store_lock,
            chat_req=chat_req,
            a_client=a_client,
            current_date=current_date
        )
        print("✅ 日付変更チェック処理完了")
    except Exception as e:
        print(f"❌ 日付変更チェック処理エラー: {e}")
    
    # 5. 会話記憶処理
    print("\n💭 会話記憶処理を実行中...")
    try:
        await process_conversation_memory(
            client_id=client_id,
            session_store=sample_session_store,
            session_store_lock=session_store_lock,
            chat_req=chat_req,
            a_client=a_client,
            current_date=current_date
        )
        print("✅ 会話記憶処理完了")
    except Exception as e:
        print(f"❌ 会話記憶処理エラー: {e}")
    
    # 6. 結果表示
    print("\n📊 処理結果:")
    print("-" * 30)
    memory_store = sample_session_store[client_id]["memory_store"]
    print(f"短期記憶: {memory_store['shortMemories'][:100]}..." if memory_store['shortMemories'] else "短期記憶: (空)")
    print(f"中期記憶: {memory_store['midMemories'][:100]}..." if memory_store['midMemories'] else "中期記憶: (空)")
    print(f"長期記憶: {memory_store['longMemories'][:100]}..." if memory_store['longMemories'] else "長期記憶: (空)")
    print(f"総合記憶: {memory_store['totalMemories'][:100]}..." if memory_store['totalMemories'] else "総合記憶: (空)")
    
    logs = sample_session_store[client_id]["long_conversation_logs"]
    print(f"midLogエントリ数: {len(logs['midLog'])}")
    print(f"longLogエントリ数: {len(logs.get('longLog', []))}")

if __name__ == "__main__":
    # 使用例1: 基本的な実行
    print("🚀 基本的な使用例を実行")
    asyncio.run(main())
    
    print("\n✨ 使用例完了!")
    print("\n💡 ヒント:")
    print("- 実際の使用時は、適切なOpenAI APIキーまたはローカルAIを設定してください")
    print("- session_storeは永続化ストレージ（JSON、DB等）と連携してください")
    print("- エラーハンドリングを本番環境に合わせて調整してください")
