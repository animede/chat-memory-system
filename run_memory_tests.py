#!/usr/bin/env python3
"""
memory.pyのシンプルなテストランナー（pytest不要）
"""
import asyncio
import sys
import os
from unittest.mock import AsyncMock, MagicMock, patch

# パスを追加してmemory.pyをインポート
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from memory import (
        check_and_handle_date_change,
        process_conversation_memory,
        _convert_logs_to_text,
        extract_recent_very_long_logs,
        _generate_and_save_summary
    )
    print("✓ memory.pyのインポートが成功しました")
except ImportError as e:
    print(f"✗ memory.pyのインポートに失敗しました: {e}")
    sys.exit(1)


class SimpleTestRunner:
    """シンプルなテストランナー"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
        
        # モックのセッションストア
        self.session_store = {
            "test_client": {
                "last_activity": "2025-08-12 10:00:00",
                "memory_store": {
                    "shortMemories": "昨日の要約テスト",
                    "midMemories": "1週間前の要約"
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
        
        # モックオブジェクト
        self.session_store_lock = MagicMock()
        self.session_store_lock.__enter__ = MagicMock(return_value=self.session_store_lock)
        self.session_store_lock.__exit__ = MagicMock(return_value=None)
        
        self.mock_chat_req = AsyncMock()
        self.mock_chat_req.return_value = "AIが生成した要約テスト"
        self.mock_a_client = MagicMock()
    
    def assert_equal(self, actual, expected, message=""):
        """簡単なアサーション"""
        if actual == expected:
            return True
        else:
            self.errors.append(f"アサーションエラー: {message}\n期待値: {expected}\n実際値: {actual}")
            return False
    
    def assert_contains(self, text, substring, message=""):
        """文字列が含まれているかチェック"""
        if substring in text:
            return True
        else:
            self.errors.append(f"アサーションエラー: {message}\n'{substring}'が'{text}'に含まれていません")
            return False
    
    def run_test(self, test_name, test_func):
        """単一のテストを実行"""
        try:
            result = test_func()
            if result:
                print(f"✓ {test_name}")
                self.passed += 1
            else:
                print(f"✗ {test_name}")
                self.failed += 1
        except Exception as e:
            print(f"✗ {test_name} - エラー: {e}")
            self.errors.append(f"テスト'{test_name}'でエラー: {e}")
            self.failed += 1
    
    async def run_async_test(self, test_name, test_func):
        """非同期テストを実行"""
        try:
            result = await test_func()
            if result:
                print(f"✓ {test_name}")
                self.passed += 1
            else:
                print(f"✗ {test_name}")
                self.failed += 1
        except Exception as e:
            print(f"✗ {test_name} - エラー: {e}")
            self.errors.append(f"テスト'{test_name}'でエラー: {e}")
            self.failed += 1
    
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
        
        # 期待される結果をチェック
        return (
            self.assert_contains(result, "ユーザー: テストメッセージ", "ユーザーメッセージの変換") and
            self.assert_contains(result, "アシスタント: アシスタントの返答", "アシスタントメッセージの変換") and
            self.assert_contains(result, "2025-08-13 09:00:00", "タイムスタンプの含有")
        )
    
    def test_convert_logs_without_prefix(self):
        """ユーザーメッセージ=がない場合のテスト"""
        logs = [
            {
                "role": "user",
                "content": "普通のメッセージ",
                "timestamp": "2025-08-13 09:00:00"
            }
        ]
        
        result = _convert_logs_to_text(logs)
        return self.assert_contains(result, "ユーザー: 普通のメッセージ", "プレフィックスなしメッセージ")
    
    def test_extract_recent_very_long_logs(self):
        """extract_recent_very_long_logs関数のテスト"""
        result = extract_recent_very_long_logs("test_client", self.session_store, max_logs=1)
        
        # 最新の1件だけを取得
        return self.assert_contains(result, "アシスタント: こんにちは！何かお手伝いできることはありますか？", "最新ログの抽出")
    
    def test_extract_empty_log(self):
        """very_long_logが存在しない場合のテスト"""
        session_store_empty = {
            "test_client": {
                "long_conversation_logs": {}
            }
        }
        
        result = extract_recent_very_long_logs("test_client", session_store_empty)
        return self.assert_equal(result, "", "空ログの処理")
    
    def test_string_conversion(self):
        """very_long_logが文字列の場合のテスト"""
        session_store_string = {
            "test_client": {
                "long_conversation_logs": {
                    "very_long_log": "古い文字列データ"
                }
            }
        }
        
        result = extract_recent_very_long_logs("test_client", session_store_string)
        converted_log = session_store_string["test_client"]["long_conversation_logs"]["very_long_log"]
        
        return (
            self.assert_equal(result, "", "文字列データの処理結果") and
            self.assert_equal(converted_log, [], "文字列からリストへの変換")
        )
    
    async def test_check_and_handle_date_change_same_date(self):
        """同じ日付の場合のテスト"""
        current_date = "2025-08-12"  # last_activityと同じ日付
        
        self.mock_chat_req.reset_mock()
        
        await check_and_handle_date_change(
            client_id="test_client",
            session_store=self.session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client,
            current_date=current_date
        )
        
        # 日付変更がないため、AI要約は実行されない
        return not self.mock_chat_req.called
    
    async def test_check_and_handle_date_change_date_changed(self):
        """日付が変更された場合のテスト"""
        current_date = "2025-08-13"  # last_activityより新しい日付
        
        self.mock_chat_req.reset_mock()
        
        await check_and_handle_date_change(
            client_id="test_client",
            session_store=self.session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client,
            current_date=current_date
        )
        
        # 日付変更があるため、AI要約が実行される
        if self.mock_chat_req.called:
            call_args = self.mock_chat_req.call_args
            return "400文字程度に日記形式で要約" in call_args[0][1]
        return False

    async def test_midlog_overflow_handling(self):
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
        
        self.mock_chat_req.reset_mock()
        
        await check_and_handle_date_change(
            client_id="test_client",
            session_store=test_session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client,
            current_date=current_date
        )
        
        # longLogが作成されたか確認
        if "longLog" in test_session_store["test_client"]["long_conversation_logs"]:
            # longLogの要約処理が呼び出されたか確認
            if self.mock_chat_req.call_count >= 2:  # midLog要約 + longLog要約
                # 1回目の呼び出し（longLog要約）をチェック
                first_call = self.mock_chat_req.call_args_list[0]
                return "600文字程度に要約" in first_call[0][1]
            else:
                print("longLog要約の呼び出しが不足しています")
        else:
            print(f"デバッグ - longLogが作成されませんでした。現在の構造: {test_session_store['test_client']['long_conversation_logs'].keys()}")
        return False

    async def test_longlog_capacity_management(self):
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
        self.mock_chat_req.reset_mock()
        
        await check_and_handle_date_change(
            client_id="test_client",
            session_store=test_session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client,
            current_date=current_date
        )
        
        # longLogが52個に制限されているか確認
        longlog_count = len(test_session_store["test_client"]["long_conversation_logs"]["longLog"])
        if longlog_count <= 52:
            print(f"デバッグ - longLogが適切に制限されました: {longlog_count}個")
            return True
        else:
            print(f"デバッグ - longLogの制限が機能していません: {longlog_count}個")
            return False
    
    async def test_generate_and_save_summary(self):
        """_generate_and_save_summary関数のテスト"""
        memory_data = "テスト用の会話ログデータ\n改行あり\rキャリッジリターンあり"
        
        self.mock_chat_req.reset_mock()
        
        await _generate_and_save_summary(
            memory_data_for_summary=memory_data,
            client_id="test_client",
            session_store=self.session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client
        )
        
        # AI要約が呼び出されたか確認
        if self.mock_chat_req.called:
            call_args = self.mock_chat_req.call_args
            prompt_text = call_args[0][1]
            # 改行が除去されているか確認（実際の出力に合わせて修正）
            if "テスト用の会話ログデータ改行ありキャリッジリターンあり" in prompt_text:
                return True
            else:
                print(f"期待された文字列が見つかりませんでした")
                return False
        else:
            print("AI要約が呼び出されませんでした")
            return False
    
    async def test_generate_summary_empty_data(self):
        """空のデータでの_generate_and_save_summary関数のテスト"""
        memory_data = "   \n\r   "  # 空白と改行のみ
        
        self.mock_chat_req.reset_mock()
        
        await _generate_and_save_summary(
            memory_data_for_summary=memory_data,
            client_id="test_client",
            session_store=self.session_store,
            session_store_lock=self.session_store_lock,
            chat_req=self.mock_chat_req,
            a_client=self.mock_a_client
        )
        
        # 空のデータなのでAI要約は呼び出されない
        return not self.mock_chat_req.called
    
    def print_results(self):
        """テスト結果を表示"""
        print(f"\n{'='*50}")
        print(f"テスト結果: {self.passed}個成功, {self.failed}個失敗")
        
        if self.errors:
            print(f"\nエラー詳細:")
            for error in self.errors:
                print(f"- {error}")
        
        if self.failed == 0:
            print("✓ すべてのテストが成功しました！")
        else:
            print("✗ 失敗したテストがあります")
        
        print(f"{'='*50}")


async def main():
    """メイン関数"""
    print("memory.py テストランナーを開始します...\n")
    
    runner = SimpleTestRunner()
    
    # 同期テスト実行
    print("=== 同期テスト ===")
    runner.run_test("ログのテキスト変換", runner.test_convert_logs_to_text)
    runner.run_test("プレフィックスなしログ変換", runner.test_convert_logs_without_prefix)
    runner.run_test("最新ログ抽出", runner.test_extract_recent_very_long_logs)
    runner.run_test("空ログ処理", runner.test_extract_empty_log)
    runner.run_test("文字列からリスト変換", runner.test_string_conversion)
    
    # 非同期テスト実行
    print("\n=== 非同期テスト ===")
    await runner.run_async_test("同じ日付処理", runner.test_check_and_handle_date_change_same_date)
    await runner.run_async_test("日付変更処理", runner.test_check_and_handle_date_change_date_changed)
    await runner.run_async_test("midLogオーバーフロー処理", runner.test_midlog_overflow_handling)
    await runner.run_async_test("longLog容量管理", runner.test_longlog_capacity_management)
    await runner.run_async_test("要約生成", runner.test_generate_and_save_summary)
    await runner.run_async_test("空データ要約", runner.test_generate_summary_empty_data)
    
    # 結果表示
    runner.print_results()
    
    return runner.failed == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
