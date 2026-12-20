# 四個後續方向與 GitHub 參考

以下為實作參考。v3.0.1 沒有引入這些程式碼、套件或服務。授權以各上游檔案為準。

|方向|上游專案|可用於本專案的部分與限制|
|---|---|---|
|控制流程圖|[StatiCFG](https://github.com/coetaur0/staticfg) · [Apache-2.0](https://github.com/coetaur0/staticfg/blob/master/LICENSE)|將 Python 分支與迴圈表示為基本區塊和邊，另做形狀比對。先測試目前 Python 語法覆蓋率，尤其是 match 和非同步流程。|
|資料流指紋|[GraphCodeBERT 的 DFG.py](https://github.com/microsoft/CodeBERT/blob/master/GraphCodeBERT/codesearch/parser/DFG.py) · [MIT](https://github.com/microsoft/CodeBERT/blob/master/LICENSE)|可從 DFG_python 觀察賦值及變數相依關係。仍需自行設計比對規則，處理別名和跨函式相依的限制。|
|個別發行副本|[watermark_pdf](https://github.com/mattdav/watermark_pdf) · MIT|該工具對 PDF 依收件人批次發行。可借鑑分配隨機副本代碼、分開封裝與保管對照表的流程。公開 ZIP 所有人取得相同內容，不能單靠它追溯個人。避免在副本中寫入個資。|
|外部簽章|[Sigstore Cosign](https://github.com/sigstore/cosign) · [Apache-2.0](https://github.com/sigstore/cosign/blob/main/LICENSE)|參考 [sign-blob](https://github.com/sigstore/cosign/blob/main/doc/cosign_sign-blob.md) 和 [verify-blob](https://github.com/sigstore/cosign/blob/main/doc/cosign_verify-blob.md) 簽署與驗證發行 ZIP，設定預期的發行者身份及簽發者。驗證可偵測發行內容變動，無法防止第三方修改本機副本。|

建議先建立可驗證來源的發行流程，再以相同測試集逐一比較控制流與資料流的新增命中數、誤判和分析耗時。個別副本只適合有獨立交付管道的情境。
