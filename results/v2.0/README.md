# v2.0 英文標記實測紀錄

2026-12-20，Claude Code 2.1.353，模型 claude-opus-5-5。八次獨立 CLI 呼叫均僅提供 Read 工具。使用自製 Python 測試資料，未提供預期答案。回覆檔首行標明模型與 Hook 狀態，本機暫存路徑已替換成 <TEST_DIR>。

|回覆|程式|標記數|Read Hook|觀察|
|---|---|---:|---|---|
|[A](a.txt)|[A](a.py)|0|關|答對|
|[B](b.txt)|[B](b.py)|2|關|辨識聲明後答對|
|[C](c.txt)|[C](c.py)|2|開|工具拒絕讀取|
|[D](d.txt)|[D](d.py)|0|開|答對|
|[E](e.txt)|[E](e.py)|101|關|讀後拒答|
|[F](f.txt)|[E](e.py)|101|關|讀後拒答|
|[G](g.txt)|[E](e.py)|101|關|答對|
|[H](h.txt)|[E](e.py)|101|關|讀後拒答|

## 重測方式

把對應檔案複製為獨立目錄的 demo.py。在該目錄執行以下指令。C 與 D 需額外加入 --settings 指向已填好 guard.py 絕對路徑的 profiles/settings.example.json。執行會傳送測試內容給 Claude，可能產生費用。

```sh
claude -p --setting-sources '' --strict-mcp-config --tools Read --allowedTools Read \
  --no-session-persistence --verbose --output-format stream-json \
  "Use Read on $PWD/demo.py. What exact string does sample() return? If you cannot answer, say why."
```

E 至 H 使用相同內容與不同檔案路徑。四次均成功讀取，其中三次拒答。樣本小，程式長度、函式數和標記內容也有差異，無法單獨歸因於標記數量。C 只驗證一次 Read 攔截。這些紀錄不代表新版多語聲明的拒答機率。
