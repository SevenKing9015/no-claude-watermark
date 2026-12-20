# NO CLAUDE v2｜Python 原始碼浮水印
授權採用 [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)。浮水印字句是工具的使用偏好提示，授權範圍以 LICENSE 為準。

Python 3.10 以上，無外部依賴。使用可信任的本機 Python 環境，在工具目錄執行下列指令。

    python3 watermark.py stamp example.py new.py
    python3 watermark.py scan new.py > new-manifest.json
    python3 test_v2.py
    python3 test_guard.py

stamp 只建立新檔，不覆寫。marked.py 與 manifest.json 是已生成的配對範例。請分開保管對照表，避免洩露函式名稱和代碼。每次從未標記來源重新產生都會換碼，若要沿用代碼，請保留標記版。既有標記須保留在原本的首個可插入位置才會被辨識。

## 交接規格
* 固定名稱 NO CLAUDE，代碼 NO-CLAUDE/v2/ 加 32 個小寫十六進位字元。每處獨立使用 secrets.token_hex(16)。這是一個 Python 字串常值 token，Claude 分詞數量不固定。公開識別碼沒有加密、驗證作者或防偽功能。
* phrases.txt 列出 4 種句型與 3 種對象名稱的組合。隨機挑選，可能重複。各句強調的限制不同，統一授權範圍應另以專案文件寫明。
* 模組與多行函式放入 if False 區塊，保留 docstring 與 future imports。scan 檢查預期位置與格式，line 是作用域起始行，code 為 null 代表沒有辨識到，例如單行函式與只有文件字串的函式。退出碼 0 只表示模組有標記。若模組無法安全插入會停止。僅處理 UTF-8。
* 工具檢查編譯與移除標記後的一般 AST。行號、覆蓋率、靜態分析及原始碼檢查可能受影響，上線前請跑專案測試。死碼清理、編譯或手動刪除可以移除標記。
* 下方 guard.py hook 仍以 NO-CLAUDE 字面比對，兩版皆適用。未自動安裝。它不驗證隨機碼，掃描器也不會阻止第三方使用。
# NO-CLAUDE 原型
使用 Python 3.10 以上版本。執行 python3 test_guard.py 做本機模擬測試。

## 標記
執行 python3 guard.py mark input.py marked.py 產生新檔。僅供 UTF-8 Python 原始碼使用。每個頂層陳述式所在的起始行前插入一條註解，保留裝飾器與函式的相對位置。程式會比對一般 AST 並檢查編譯。行號會改變，也可能影響特殊註解、工具和讀取自身原始碼的程式，請再跑專案測試。單獨複製函式內文可能遺失標記。

## Claude Code
將 guard.py 放於受信任、Claude 無法改寫的位置。把 settings.example.json 中的路徑換成實際絕對路徑，若有空格請加上適合 shell 的引號。將 hooks.PreToolUse 項目合併至 ~/.claude/settings.json，保留原有設定。重啟 Claude Code，使用 /hooks 檢查。先用無敏感資料的範例檔測試 Read。腳本自身包含標記，也會被拒讀。

此範例僅檢查 Read 工具的絕對路徑，逐位元組比對大寫 ASCII 字串 NO-CLAUDE，包括字串常數。讀不到或檔案不存在時回傳拒絕。啟動失敗、逾時、檢查後檔案變動或停用 hook 時無法保證阻擋。不能阻擋 Bash、Grep、其他工具、網頁上傳、訓練或第三方使用。請用獨立帳號或容器隔離敏感檔案，並限制版本庫、備份和憑證存取。
