# Memory System Changelog

## 2025-08-19: totalMemories機能の追加

### 変更概要
短期・中期・長期記憶を統合した総合記憶（totalMemories）機能を追加し、4階層記憶システムを実現

### 具体的な変更
1. **totalMemories機能の実装**
   - shortMemories、midMemories、longMemoriesを統合した包括的要約を自動生成
   - 600文字程度でユーザーの特徴、好み、継続的関心事を包括的に要約
   - 時系列を意識した重要情報の統合

2. **`_generate_total_memories`関数の追加**
   - 各種メモリから内容を取得し構造化
   - AI による総合要約の生成
   - セッションストアへの保存機能

3. **テストケースの追加**
   - totalMemories機能のテストケース追加
   - サンプルデータにtotalMemories項目追加

4. **ドキュメントの更新**
   - README.mdで4階層記憶システムとして説明更新
   - dashboard_server.pyのサンプルデータにtotalMemories追加

### 実装ファイル
- `memory.py`: _generate_total_memories関数追加、process_conversation_memory更新
- `test_memory.py`: totalMemoriesテストケース追加
- `dashboard_server.py`: サンプルデータ更新
- `README.md`: 機能説明更新

### システム構成
4階層記憶システム: shortMemories → midMemories → longMemories → totalMemories

## 2025-08-13: longLog保持期間の変更

### 変更概要
longLogの処理動作を修正し、要約後のクリアを廃止して長期的なデータ保持を実現

### 具体的な変更
1. **longLogクリア処理の廃止**
   - 要約処理後にlongLogをクリアしていた処理を削除
   - 歴史的なコンテキストを保持するため

2. **容量制限の導入**
   - longLogが52件（約1年分）を超えた場合、古いログから削除
   - 無制限な成長を防ぎつつ、長期的な記憶を維持

3. **デバッグログの追加**
   - longLog削除時の動作をログで追跡可能に
   - トラブルシューティングの向上

### 実装ファイル
- `memory.py`: 主要なロジック変更
- `test_memory.py`: pytest用テストケース追加
- `run_memory_tests.py`: スタンドアロンテストケース追加
- `MEMORY_SYSTEM_GUIDE.md`: ドキュメント更新

### テスト結果
✅ 全11テストが成功
✅ longLog容量管理機能が正常動作
✅ 52件制限が適切に機能

### 影響
- より長期的な会話コンテキストの保持
- ストレージ効率の改善（制限付き成長）
- システムの安定性向上
