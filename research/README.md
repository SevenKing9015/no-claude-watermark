# Python 來源結構比對與驗證

目的為提高刪除聲明後仍能辨識程式來源的機會。原始碼不會被修改，執行時也沒有新增依賴。這不會阻止別人修改公開副本，且相似度無法證明歸屬或違約。

## 試用

在解壓後的專案根目錄執行。建立基準和比對時使用相同的 Python 主、次版本。實測使用 Python 3.14.4。

    python3 -I research/structure.py record /tmp/my-reference.json guard.py noclaude/python_source.py
    python3 -I research/structure.py check /tmp/my-reference.json guard.py
    python3 research/bench.py
    python3 research/bench.py --holdout

示範基準檔僅供測試。正式使用應放在外部唯讀位置。record 拒絕覆蓋檔案。check 回傳 1 代表有候選相似函式，0 代表受評函式中無命中，2 代表沒有足夠特徵。語法或 I/O 錯誤也可能回傳非零，應另查錯誤訊息。

## 方法

參考 [NiCad](https://github.com/CordyJ/Open-NiCad) 的程式碼正規化概念，以及 [Collberg 與 Sahoo](https://www2.cs.arizona.edu/~collberg/content/research/papers/collberg05software.pdf) 以程式變換評估浮水印耐受性的做法。本工具自行實作，未採用論文的頻域浮水印。

在記憶體排除 v2 標記與 pass，對 if 的雙重否定、單元素元組取值及常值字串相加進行正規化。每個函式按前序走訪語法樹，保留節點種類和子節點數，忽略名稱及常數值。每連續 6 個節點產生一個摘要。至少 40 個不同摘要才受評。用集合交集大小除以聯集大小取得 Jaccard 相似度，取最高者。0.60 是試驗門檻。較短片段和較寬鬆門檻會增加誤判風險。摘要不能代替原始檔案的完整性驗證。

## 測量

第一批 guard.py 和 noclaude/ 下的浮水印模組 用於選參數，第二批 integrity.py 和 research/structure.py 另行檢驗。合計 17 個頂層函式，16 個達門檻。每批建立自己的原版指紋，再比對同一批程式的變體。各列重複使用相同函式。詳見 results.txt。

|變體|第一批|第二批|
|---|---:|---:|
|去標記及重排格式|9/9|7/7|
|再改識別字|9/9|7/7|
|反轉頂層函式順序，保留標記|9/9|7/7|
|改名後插入空操作|9/9|7/7|
|上述變體再將 if 條件改為雙重否定|9/9|7/7|

最後一列若提高門檻至 0.70，分別為 9/9、7/7。改名與改寫測試只測語法結構，沒有執行變體或證明語意等價。兩組各自對照同一批 157 個 Python 標準庫檔案的 2747 個合格函式，兩次皆未命中。未測近似樣板、大規模重構、跨語言移植或工程師實際耗時。

## 選用的 Read Hook

在隔離環境中，將 profiles/settings.example.json 的 command 改為 python3 -I /trusted/structure.py hook /trusted/reference.json，使用實際絕對路徑。僅做過本機模擬，未安裝。標記字面命中時拒讀。對副檔名 .py、.pyw、.pyi 加做結構比對，命中、解析失敗或基準讀取失敗會拒讀。短函式仍可能放行。對大型或不可信資料應另設資源上限。Hook 不涵蓋其他途徑。

建議先以 check 人工複核誤判，再決定是否啟用 Hook。發行前用受保護的 integrity.py 和基準比對完整快照。若要求外部人員無法取得核心邏輯，請將該部分保留在權限管控的服務中。已公開副本無法收回。
