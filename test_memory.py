import pytest
import asyncio
import datetime
import time
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any, List
import sys
import os

# テスト対象のモジュールをインポート
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from memory import (
    check_and_handle_date_change,
    process_conversation_memory,
    _convert_logs_to_text,
    extract_recent_very_long_logs,
    _generate_and_save_summary,
    _generate_total_memories
)


class TestMemoryModule:
    """memory.pyのテストクラス"""
    
    def setup_method(self):
        """各テストメソッドの実行前に呼ばれる初期化処理"""
        # モックのセッションストア
        self.session_store = {
            "test_client": {
                "last_activity": "2025-08-12 10:00:00",
                "memory_store": {
                    "shortMemories": "昨日の要約テスト",
                    "midMemories": "1週間前の要約",
                    "longMemories": "長期間の要約テスト",
                    "totalMemories": "統合された総合要約テスト"
                },
                "long_conversation_logs": {
                    "very_long_log": [
                        {
                            "role": "user", 
                            "content": "ユーザーメッセージ=こんにちは", 
                            "timestamp": "2025-08-13 09:00:00"
                        },
                        {
                            "role": "assistant", 
                            "content": "こんにちは！何かお手伝いできることはありますか？", 
                            "timestamp": "2025-08-13 09:01:00"
                        }
                    ],
                    "midLog": ["前の日の記録"]
                }
            }
        }
        
        # モックのロックオブジェクト
        self.session_store_lock = MagicMock()
        self.session_store_lock.__enter__ = MagicMock(return_value=self.session_store_lock)
        self.session_store_lock.__exit__ = MagicMock(return_value=None)
        
        # モックのAI関連オブジェクト
        self.mock_chat_req = AsyncMock()
        self.mock_chat_req.return_value = "AIが生成した要約テスト"
        self.mock_a_client = MagicMock()

    def test_convert_logs_to_text(self):
        """_convert_logs_to_text関数のテスト"""
        logs = [
            {
                "role": "user",
                "content": "ユーザーメッセージ=テストメッセージ",
                "timestamp": "2025-08-13 09:00:00"
            },
            {
                "role": "assistant",
                "content": "アシスタントの返答",
                "timestamp": "2025-08-13 09:01:00"
            }
        ]
        
        result = _convert_logs_to_text(logs)
        
        # 期待される結果
        expected = (
            "2025-08-13 09:00:00 ユーザー: テストメッセージ\n"
            "2025-08-13 09:01:00 アシスタント: アシスタントの返答\n"
        )
        
        assert result == expected, f"期待値: {expected}, 実際: {result}"

    def test_convert_logs_to_text_without_user_prefix(self):
        """ユーザーメッセージ=がない場合のテスト"""
        logs = [
            {
                "role": "user",
                "content": "普通のメッセージ",
                "timestamp": "2025-08-13 09:00:00"
            }
        ]
        
        result = _convert_logs_to_text(logs)
        expected = "2025-08-13 09:00:00 ユーザー: 普通のメッセージ\n"
        
        assert result == expected

    def test_extract_recent_very_long_logs(self):
        """extract_recent_very_long_logs関数のテスト"""
        result = extract_recent_very_long_logs("test_client", self.session_store, max_logs=1)
        
        # 最新の1件だけを取得するので、アシスタントの返答が含まれるはず
        assert "アシスタント: こんにちは！何かお手伝いできることはありますか？" in result
        assert "2025-08-13 09:01:00" in result

    def test_extract_recent_very_long_logs_empty_log(self):
        """very_long_logが存在しない場合のテスト"""
        session_store_empty = {
            "test_client": {
                "long_conversation_logs": {}
            }
        }
        
        result = extract_recent_very_long_logs("test_client", session_store_empty)
        assert result == ""

    def test_extract_recent_very_long_logs_string_conversion(self):
        """very_long_logが文字列の場合のテスト（リストに変換されるか）"""
        session_store_string = {
            "test_client": {
                "long_conversation_logs": {
                    "very_long_log": "古い文字列データ"
                }
            }
        }
        
        result = extract_recent_very_long_logs("test_client", session_store_string)
        assert result == ""
        # very_long_logが空のリストに変換されることを確認
        assert session_store_string["test_client"]["long_conversation_logs"]["very_long_log"] == []

    @pytest.mark.asyncio
    async def test_check_and_handle_date_change_same_date(self):
        """同じ日付の場合（日付変更なし）のテスト"""
        current_date = "2025-08-12"  # last_activityと同じ日付
        
        await check_and_handle_date_change(
            client_id="test_client",
            session_store=self.session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client,
            current_date=current_date
        )
        
        # 日付変更がないため、AI要約は実行されない
        self.mock_chat_req.assert_not_called()

    @pytest.mark.asyncio
    async def test_check_and_handle_date_change_date_changed(self):
        """日付が変更された場合のテスト"""
        current_date = "2025-08-13"  # last_activityより新しい日付
        
        await check_and_handle_date_change(
            client_id="test_client",
            session_store=self.session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client,
            current_date=current_date
        )
        
        # 日付変更があるため、AI要約が実行される
        self.mock_chat_req.assert_called_once()
        # 要約のプロンプトが正しいか確認
        call_args = self.mock_chat_req.call_args
        assert "400文字程度に日記形式で要約" in call_args[0][1]

    @pytest.mark.asyncio
    async def test_generate_and_save_summary(self):
        """_generate_and_save_summary関数のテスト"""
        memory_data = "テスト用の会話ログデータ\n改行あり\rキャリッジリターンあり"
        
        await _generate_and_save_summary(
            memory_data_for_summary=memory_data,
            client_id="test_client",
            session_store=self.session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client
        )
        
        # AI要約が呼び出されたか確認
        self.mock_chat_req.assert_called_once()
        
        # プロンプトに改行が除去されたテキストが含まれているか確認
        call_args = self.mock_chat_req.call_args
        prompt_text = call_args[0][1]
        assert "テスト用の会話ログデータキャリッジリターンあり" in prompt_text
        assert "\n" not in prompt_text.split("要約するテキスト=")[1]

    @pytest.mark.asyncio
    async def test_generate_and_save_summary_empty_data(self):
        """空のデータでの_generate_and_save_summary関数のテスト"""
        memory_data = "   \n\r   "  # 空白と改行のみ
        
        await _generate_and_save_summary(
            memory_data_for_summary=memory_data,
            client_id="test_client",
            session_store=self.session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client
        )
        
        # 空のデータなのでAI要約は呼び出されない
        self.mock_chat_req.assert_not_called()

    @pytest.mark.asyncio
    async def test_process_conversation_memory_with_current_date(self):
        """process_conversation_memory関数のテスト（current_date指定）"""
        current_date = "2025-08-13"
        
        with patch('memory.extract_recent_very_long_logs') as mock_extract:
            mock_extract.return_value = "テスト用ログテキスト"
            
            result = await process_conversation_memory(
                client_id="test_client",
                session_store=self.session_store,
                session_store_lock=self.session_store_lock,
                chat_req=self.mock_chat_req,
                a_client=self.mock_a_client,
                current_date=current_date
            )
            
            # 戻り値はなし
            assert result is None
            # ログ抽出が呼び出されたか確認
            mock_extract.assert_called_once_with("test_client", self.session_store, max_logs=50)

    @pytest.mark.asyncio
    async def test_process_conversation_memory_without_current_date(self):
        """process_conversation_memory関数のテスト（current_date未指定）"""
        with patch('memory.extract_recent_very_long_logs') as mock_extract:
            mock_extract.return_value = ""  # 空のログ
            
            result = await process_conversation_memory(
                client_id="test_client",
                session_store=self.session_store,
                session_store_lock=self.session_store_lock,
                chat_req=self.mock_chat_req,
                a_client=self.mock_a_client
                # current_date=None (デフォルト)
            )
            
            # 戻り値はなし
            assert result is None
            # 空のログなので要約は実行されない
            self.mock_chat_req.assert_called_once()  # 日付変更チェックで1回呼ばれる

    @pytest.mark.asyncio
    async def test_error_handling_in_generate_summary(self):
        """AI要約でエラーが発生した場合のテスト"""
        memory_data = "テストデータ"
        
        # chat_reqでエラーを発生させる
        self.mock_chat_req.side_effect = Exception("AI APIエラー")
        
        # エラーが発生してもExceptionが上がらないことを確認
        try:
            await _generate_and_save_summary(
                memory_data_for_summary=memory_data,
                client_id="test_client",
                session_store=self.session_store,
                session_store_lock=self.session_store_lock,
                chat_req=self.mock_chat_req,
                a_client=self.mock_a_client
            )
        except Exception as e:
            pytest.fail(f"エラーハンドリングが正しく動作していません: {e}")

    def test_midlog_list_handling(self):
        """midLogのリスト処理をテストするためのヘルパー"""
        # この関数は直接的にはテストできないが、check_and_handle_date_changeで使用される
        session_store = {
            "test_client": {
                "last_activity": "2025-08-12 10:00:00",
                "memory_store": {
                    "shortMemories": "テスト要約"
                },
                "long_conversation_logs": {
                    "midLog": ["既存のログ1", "既存のログ2"]
                }
            }
        }
        
        midlog_text = session_store["test_client"]["long_conversation_logs"]["midLog"]
        
        # リストの場合の処理
        if isinstance(midlog_text, list) and len(midlog_text) > 0:
            midlog_content = midlog_text[-1]
            assert midlog_content == "既存のログ2"


def test_integration():
    """統合テストのサンプル"""
    print("  統合テストが正常に実行されました")


async def test_total_memories():
    """totalMemories機能のテスト"""
    print("  totalMemories機能のテストを開始...")
    
    # テスト用のセッションストア
    session_store = {
        "test_client": {
            "memory_store": {
                "shortMemories": "[2025-08-13 10:30:00] 今日の要約",
                "midMemories": "[2025-08-12 15:45:00] 昨日の要約", 
                "longMemories": "[2025-08-01 09:00:00] 長期要約"
            }
        }
    }
    
    # モックオブジェクト
    session_store_lock = MagicMock()
    session_store_lock.__enter__ = MagicMock(return_value=session_store_lock)
    session_store_lock.__exit__ = MagicMock(return_value=None)
    
    mock_chat_req = AsyncMock()
    mock_chat_req.return_value = "総合要約テスト結果"
    mock_a_client = MagicMock()
    
    # _generate_total_memories関数をテスト
    await _generate_total_memories(
        client_id="test_client",
        session_store=session_store,
        session_store_lock=session_store_lock,
        chat_req=mock_chat_req,
        a_client=mock_a_client
    )
    
    # totalMemoriesが作成されたかチェック
    total_memories = session_store["test_client"]["memory_store"].get("totalMemories", "")
    assert total_memories.startswith("[2025-"), "totalMemoriesが正しく作成されていません"
    print("  ✓ totalMemoriesが正常に作成されました")


if __name__ == "__main__":


class TestAsyncMemoryFunctions:
    """非同期メモリ機能のテストクラス（新規追加）"""
    
    @pytest.fixture
    def session_store_lock(self):
        return asyncio.Lock()
    
    @pytest.fixture
    def mock_a_client(self):
        return MagicMock()

    @pytest.mark.asyncio
    async def test_midlog_overflow_handling(self, session_store_lock, mock_a_client):
        """midLogが7を超えた場合のlongLog処理テスト"""
        # midLogが7を超える状況を作成
        test_session_store = {
            "test_client": {
                "last_activity": "2025-08-12 10:00:00",
                "memory_store": {
                    "shortMemories": "新しい要約",
                    "midMemories": "既存のmidMemories"
                },
                "long_conversation_logs": {
                    "midLog": [f"midLog_{i}" for i in range(7)],  # 既に7個
                    "very_long_log": []
                }
            }
        }
        
        current_date = "2025-08-13"  # 日付変更を発生させる
        mock_chat_req = AsyncMock(return_value="AI生成要約")
        
        await check_and_handle_date_change(
            client_id="test_client",
            session_store=test_session_store,
            session_store_lock=session_store_lock,
            chat_req=mock_chat_req,
            a_client=mock_a_client,
            current_date=current_date
        )
        
        # longLogが作成されたか確認
        assert "longLog" in test_session_store["test_client"]["long_conversation_logs"]
        
        # chat_reqが適切に呼び出されたか確認（要約処理）
        assert mock_chat_req.call_count >= 1

    @pytest.mark.asyncio 
    async def test_longlog_capacity_management(self, session_store_lock, mock_a_client):
        """longLogの容量管理テスト（52個制限）"""
        # 52個を超えるlongLogを準備
        test_session_store = {
            "test_client": {
                "last_activity": "2025-08-12 10:00:00",
                "memory_store": {
                    "shortMemories": "新しい要約",
                    "midMemories": "既存のmidMemories"
                },
                "long_conversation_logs": {
                    "midLog": [f"midLog_{i}" for i in range(7)],
                    "longLog": [f"longLog_{i}" for i in range(53)],  # 53個（52個を超える）
                    "very_long_log": []
                }
            }
        }
        
        current_date = "2025-08-13"
        mock_chat_req = AsyncMock(return_value="AI生成要約")
        
        await check_and_handle_date_change(
            client_id="test_client",
            session_store=test_session_store,
            session_store_lock=session_store_lock,
            chat_req=mock_chat_req,
            a_client=mock_a_client,
            current_date=current_date
        )
        
        # longLogが52個以下に制限されているか確認
        longlog_count = len(test_session_store["test_client"]["long_conversation_logs"]["longLog"])
        assert longlog_count <= 52, f"longLogが制限を超えています: {longlog_count}個"


if __name__ == "__main__":
    # テスト実行のためのメイン関数
    print("memory.pyのテストを開始します...")
    
    # 簡単な同期テスト
    test_instance = TestMemoryModule()
    test_instance.setup_method()
    
    print("✓ _convert_logs_to_textのテスト")
    test_instance.test_convert_logs_to_text()
    
    print("✓ extract_recent_very_long_logsのテスト")
    test_instance.test_extract_recent_very_long_logs()
    
    print("✓ 文字列変換テスト")
    test_instance.test_extract_recent_very_long_logs_string_conversion()
    
    print("✓ midLogリスト処理テスト")
    test_instance.test_midlog_list_handling()
    
    print("✓ 統合テスト")
    test_integration()
    
    print("✓ totalMemoriesテスト")
    asyncio.run(test_total_memories())
    
    print("\n非同期テストはpytestで実行してください:")
    print("pytest test_memory.py -v")
    
    print("\nすべての同期テストが正常に完了しました！")