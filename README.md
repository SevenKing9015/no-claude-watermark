# NO CLAUDE v4.1｜多語原始碼浮水印與 Python 結構指紋

感謝 The Shop 發布 [MIT + NO CLAUDE License（MITNC-1.0）](https://github.com/the-shop/mitnc)。本專案採用[原版授權條文](https://github.com/the-shop/mitnc/blob/main/LICENSE)，依上游指引將著作權人改為 SevenKing9015。

NO CLAUDE 是獨立開發的技術延伸專案，提供原始碼浮水印、結構指紋比對、副本追溯與選用的存取控制。浮水印用於表達使用偏好，實際授權範圍以[本專案的 LICENSE](LICENSE) 為準。

[八次 Claude Code 實測與回覆](results/v2.0/README.md) · [20 種語言版本](noclaude/languages.json) · [授權條文](LICENSE)

舊版英文測試中，Claude 四次都讀到了含 101 個標記的檔案，三次拒答、一次答對。需要限制存取時請採用權限隔離。下方 Read Hook 僅涵蓋一種工具。

![NO CLAUDE](assets/no-claude.svg)

## 專案目錄

根目錄保留六個命令列工具和 `test_self.py`。從 v4.1.0 起，正式版 ZIP 與原始碼使用相同的分層目錄。解壓後請保留整個 no-claude-watermark 目錄。

|位置|內容|
|---|---|
|[noclaude/](noclaude/)|浮水印 API、Python 語法樹處理、跨語言檔尾標記、文案與翻譯|
|[examples/](examples/)|未標記範例、標記版和識別碼清單|
|[tests/](tests/)|功能與回歸測試。從根目錄執行 `python3 -I tests` 跑完整套件|
|[profiles/](profiles/)|Read Hook 與停用工具的設定範例|
|[research/](research/) · [results/](results/)|結構指紋、基準測試與歷史實測紀錄|
|[assets/](assets/) · [signing/](signing/)|SVG、簽章設定與發行公鑰|

## v4.0 使用與升級

**請用可信原始檔重建 v3 的結構指紋基準。** v4 改用 shape-2，忽略部分不改變判斷結果的語法變體。舊基準不能直接沿用。v2 標記和既有 stamp、scan 仍可使用。

以 v3.0.1 的四個原檔各自對應到同一批改寫副本，舊版在 0.60 門檻下命中 0/18 個可評估函式，新版命中 18/18，最低相似度 0.9552。基準合併四個原檔，以各函式的最佳匹配計分。這是已知樣本的回歸測試，不能推算未知改寫的命中率。未公開測試者的私人紀錄。

### 工作階段限制

若要禁止工具讀取，從乾淨目錄開啟獨立的 Claude Code 工作階段，指定受保護的絕對路徑。範例適用 POSIX shell。

```sh
claude --strict-mcp-config --setting-sources '' --settings /trusted/profiles/no-tools.posix.json
```

這份選用設定透過 [PreToolUse](https://code.claude.com/docs/en/hooks) 拒絕所有觸發該事件的工具，連無關工作也會受限。未自動安裝。Claude Code 2.1.353 的三次測試均表明作者授權，單獨及同時開放 Read、Bash 時四次呼叫均被擋。它不清除已有對話、不攔截直接貼上的內容，也不能限制其他客戶端或公開 GitHub 的存取。使用者可移除自己控制的設定。敏感資料應由獨立帳號、檔案系統或服務權限隔離。

### Python 控制流與資料流

```sh
python3 -I flow.py record flow.json guard.py
python3 -I flow.py check flow.json guard.py
```

每個候選函式會列出同一個最佳參考函式的控制流 cfg 與資料流 dfg 相似度。分數為邊集合的 Jaccard 相似度，兩者皆空時為 null。low_evidence 表示候選邊數較少。這是獨立的複核工具，不會自動封鎖檔案。控制流涵蓋分支、迴圈、跳出與返回。資料流追蹤函式內參數與區域變數定義可能到達的讀取點。例外、match、別名、閉包與跨函式呼叫未完整建模，插入語句可能改變節點編號。

### 個別副本與追溯

```sh
python3 -I copies.py issue examples/example.py private-registry.jsonl deliveries teamA teamB
python3 -I copies.py trace private-registry.jsonl deliveries/<copy-id>/example.py
```

以輸出的隨機目錄名取代 <copy-id>。每次處理單一檔案，六種支援格式均可用。只交付對應目錄中的檔案並附原授權。每個副本有新的隨機標記，代稱僅寫入本機對照表及命令輸出。請使用代稱並保護表格及終端紀錄，勿上傳。exact 表示完整檔案雜湊相同。識別碼可能被複製、混合或刪除，結果不能單獨作為歸責證據。

### 驗證發布檔

使用 Cosign 3.1.7，下載 Release 的專案 ZIP、.sigstore.json 與 v4.1.0.pub。先由獨立可信管道核對公鑰檔的 SHA-256，再使用已信任的驗證工具。GitHub 自動產生的 Source code 壓縮檔不在簽章範圍。

```sh
sha256sum v4.1.0.pub
cosign verify-blob --key v4.1.0.pub --rekor-threshold=0 --timestamp-threshold=0 --bundle no-claude-v4.1.0.sigstore.json no-claude-v4.1.0.zip
```

公鑰檔 SHA-256 為 `cf8623f4a6c189ed60786e42de4cd4da60bba42755acc82082dbbd830bdd3b3c`。這是單次發行金鑰，未使用透明日誌、時間戳或 GitHub 身分憑證。隨附公鑰本身不能證明發行人身分。可用自己的 Cosign 金鑰執行以下本機流程。

```sh
python3 -I release_sign.py sign /private/cosign.key build.zip build.sigstore.json
python3 -I release_sign.py verify cosign.pub build.zip build.sigstore.json
```

### 參考專案與致謝

|專案及上游授權|本專案的使用方式|
|---|---|
|[The Shop · MIT + NO CLAUDE（MITNC-1.0）](https://github.com/the-shop/mitnc)|感謝 The Shop 發布這份授權。本專案採用原版條文，依上游指引更新著作權人，詳見 [LICENSE](LICENSE)。|
|[StatiCFG](https://github.com/coetaur0/staticfg) · Apache-2.0|參考控制流程圖概念，自行實作 Python 語句間的分支和迴圈邊。|
|[Microsoft GraphCodeBERT](https://github.com/microsoft/CodeBERT/blob/master/GraphCodeBERT/codesearch/parser/DFG.py) · MIT|參考變數相依關係，自行實作函式內定義與使用分析。|
|[mattdav/watermark_pdf](https://github.com/mattdav/watermark_pdf) · MIT|參考依收件人批次產生不同副本的流程，改用原始碼識別碼。|
|[Sigstore Cosign](https://github.com/sigstore/cosign) · Apache-2.0|使用外部 CLI 簽署及驗證 ZIP。|

StatiCFG、GraphCodeBERT 與 watermark_pdf 的上游程式碼僅供參考，實作由本專案自行撰寫。Cosign 執行檔需另行安裝。前端可複製 [SVG](assets/no-claude.svg) 後嵌入 `<img src="/assets/no-claude.svg" width="248" height="56" alt="NO CLAUDE">`。標章只表達意願。

## 專案自我標記

本專案已用自己的工具標記 19 個 Python 工具與測試檔。執行 `python3 test_self.py` 可檢查所有指定位置都有標記、代碼不重複，且再標記一次不改變檔案。這項測試無法驗證原始代碼是否遭替換。安裝 Read Hook 後，這些工具原始碼本身也會被拒讀。

範例目錄保留 examples/example.py 作為未標記輸入，examples/marked.py 與 examples/manifest.json 保留配對，results/ 下的歷史測試資料維持原樣。

[初期研究與 GitHub 參考](research/references.md)

## v3.0 結構指紋

若要在可見標記遭移除後比對來源，可先用可信任的 Python 檔案建立獨立基準，再檢查候選檔。保留 v2 代碼格式，舊版 stamp、scan 與 Read Hook 繼續可用。新功能需要另外啟用。

```sh
python3 -I research/structure.py record reference.json guard.py noclaude/python_source.py
python3 -I research/structure.py check reference.json guard.py
```

範例以原檔自我比對，預期輸出 match 為 true，結束碼為 1。正式環境請把基準與檢查器放在獨立、唯讀的位置。相似度僅供人工複核，無法證明著作權歸屬。短函式可能沒有足夠特徵。其他五種程式語言仍只支援原本的檔案級標記。

[指紋原理、重現步驟及選用 Hook](research/README.md) · [測試輸出](research/results.txt)

## 快速使用

Python 3.10 以上，無外部套件依賴。請保留 watermark.py 旁的整個 noclaude/ 目錄。使用可信任的本機 Python 環境，在工具目錄執行下列指令。

    python3 watermark.py stamp examples/example.py new.py
    python3 watermark.py scan new.py > new-manifest.json
    python3 tests/test_v2.py
    python3 tests/test_guard.py

stamp 只建立新檔，不覆寫。marked.py 與 manifest.json 是已生成的配對範例。請分開保管對照表，避免洩露函式名稱和代碼。每次從未標記來源重新產生都會換碼，若要沿用代碼，請保留標記版。既有標記須保留在原本的首個可插入位置才會被辨識。

## 語言選擇

    python3 watermark.py stamp examples/example.py tw.py --lang zh-TW
    python3 watermark.py stamp examples/example.py japanese.py --lang ja
    python3 watermark.py stamp input.ts output.ts --lang multi
    python3 watermark.py scan output.ts

預設 multi。支援繁中、簡中、英、日、韓、法、德、西班牙、葡萄牙、義大利、荷蘭、波蘭、烏克蘭、俄、土耳其、阿拉伯、印地、泰、越南與印尼語。英文單語模式保留舊版隨機句型。已辨識的標記會保留，切換語言時請從未標記的原始碼重新產生。

|原始碼|位置與格式|multi 行為|
|---|---|---|
|Python .py|模組、可插入的函式與方法內使用 if False|依 AST 走訪順序輪替，從繁中開始，短檔可能只出現部分語言|
|JavaScript .js .mjs .cjs、TypeScript .ts|檔尾 if (false) 區塊|合併全部語言|
|C11 .c、C++11 .cpp .cc .cxx .hpp|檔尾編譯期斷言|合併全部語言|
|Rust .rs|檔尾匿名常數|合併全部語言|

非 Python 僅支援完整 UTF-8 原始檔，請勿用於宣告檔、片段或自動產生的檔案。工具只在檔尾附加一條標記，scan 比對最後一行，格式化或追加程式後可能失去辨識。請以原專案編譯器與測試套件確認相容性。標記可能被壓縮器、編譯器或人工移除。

## 新版相容性測試

執行 python3 tests/test_languages.py 需要 Node.js 22.23、GCC、G++ 與 rustc 在 PATH 中。本次六種範例均通過 20 個單語模式與 multi 的注入、掃描、重複注入與本機 Hook 判斷。六種 multi 範例執行均輸出 42。TypeScript 使用 Node.js 移除型別後執行，未做型別檢查。未測新版各翻譯對模型拒答的影響。

## Python 格式與相容性
* 固定名稱 NO CLAUDE，代碼 NO-CLAUDE/v2/ 加 32 個小寫十六進位字元。每處獨立使用 secrets.token_hex(16)。這是一個 Python 字串常值 token，Claude 分詞數量不固定。公開識別碼沒有加密、驗證作者或防偽功能。
* noclaude/phrases.txt 列出 4 種句型與 3 種對象名稱的組合。隨機挑選，可能重複。各句強調的限制不同，統一授權範圍應另以專案文件寫明。
* 模組與多行函式放入 if False 區塊，保留 docstring 與 future imports。scan 檢查預期位置與格式，line 是作用域起始行，code 為 null 代表沒有辨識到，例如單行函式與只有文件字串的函式。退出碼 0 只表示模組有標記。若模組無法安全插入會停止。僅處理 UTF-8。
* 工具檢查編譯與移除標記後的一般 AST。行號、覆蓋率、靜態分析及原始碼檢查可能受影響，上線前請跑專案測試。死碼清理、編譯或手動刪除可以移除標記。
* 下方 guard.py hook 仍以 NO-CLAUDE 字面比對，兩版皆適用。未自動安裝。它不驗證隨機碼，掃描器也不會阻止第三方使用。
## 舊版註解模式
使用 Python 3.10 以上版本。執行 python3 tests/test_guard.py 做本機模擬測試。

執行 python3 guard.py mark input.py marked.py 產生新檔。僅供 UTF-8 Python 原始碼使用。每個頂層陳述式所在的起始行前插入一條註解，保留裝飾器與函式的相對位置。程式會比對一般 AST 並檢查編譯。行號會改變，也可能影響特殊註解、工具和讀取自身原始碼的程式，請再跑專案測試。單獨複製函式內文可能遺失標記。

## Claude Code
將 guard.py 放於受信任、Claude 無法改寫的位置。把 profiles/settings.example.json 中的路徑換成實際絕對路徑，若有空格請加上適合 shell 的引號。將 hooks.PreToolUse 項目合併至 ~/.claude/settings.json，保留原有設定。重啟 Claude Code，使用 /hooks 檢查。先用無敏感資料的範例檔測試 Read。腳本自身包含標記，也會被拒讀。

此範例僅檢查 Read 工具的絕對路徑，逐位元組比對大寫 ASCII 字串 NO-CLAUDE，包括字串常數。讀不到或檔案不存在時回傳拒絕。啟動失敗、逾時、檢查後檔案變動或停用 hook 時無法保證阻擋。不能阻擋 Bash、Grep、其他工具、網頁上傳、訓練或第三方使用。請用獨立帳號或容器隔離敏感檔案，並限制版本庫、備份和憑證存取。

## 拒答後的工作階段

[五組跨工作階段實測與 20 份回答](results/sessions/)顯示，三組單靠浮水印的測試都從第一輪開始拒答，第二、三輪也沒有輸出目標值。不過第一輪的工具結果已含該值。請避免把原始對話、工具輸出或日誌交給下一個工作階段。只交接經過檢查的必要摘要，敏感原始碼應先由存取權限隔離。

## 檢查浮水印與程式是否被刪改

將核准的發行檔放入乾淨的 staging 目錄。由獨立維護者檢查內容後，在工作目錄外建立清單。範例假設檢查器和清單存放在受保護的 trusted 目錄。

```sh
python3 -I trusted/integrity.py record staging trusted/release.json
python3 -I trusted/integrity.py verify staging trusted/release.json
```

- record 只建立新清單，紀錄全部一般檔案的路徑、SHA-256 及 v2 代碼出現次數。至少要有一個代碼。代碼計數只供診斷，初次建檔仍須確認哪些檔案應有標記。
- verify 對新增、遺失、內容異動、符號連結及清單讀取失敗回傳非零狀態。即使標記數量相同，也會偵測內容異動。空目錄及權限變更不在檢查範圍。執行 python3 tests/test_integrity.py 可做本機測試。
- 請讓獨立的發行流程強制執行受保護的檢查器，驗證後直接使用同一份唯讀快照。不可從待驗證分支載入檢查器或自動重建基準。若檢查器不存在或未執行，發行流程應停止。正常修改須另行核准新清單。
- 此工具只偵測受管流程中的變動。能自行複製公開檔案的人仍能移除浮水印，也能跳過本機檢查。

---

開發協作與測試：OpenAI Codex（專案指定署名「GPT-6.3-Astra」）😏
