# 第 13 週習題：用 AI 與 `minilib` 學習 Lean 數學證明

## 1. 我看懂了 Lean 在「證明什麼」？

在傳統紙筆數學中，證明是寫給人類看的文字推導，常依賴「顯然可知」或跳過中間細節；但在 **Lean 4**（以依賴型別理論為基礎的互動式定理證明器與函數式程式語言）中，數學證明被徹底轉化為**型別檢查（Type Checking）**：

1. **命題即型別（Propositions as Types）**
   在 Lean 中，每一個數學命題（例如邏輯蘊含、自然數加法交換律、數論定理）都是一個型別（位於 `Prop` 層級）。要主張某個命題為真，等同於宣告「存在一個符合該型別規格的值」。
2. **證明即程式／項（Proofs as Terms / Programs）**
   寫出一個定理的證明，本質上是在建構一個型別完全吻合的證明項（proof term）。在實際撰寫時，我們通常使用 `tactic`（策略，如 `intro`、`apply`、`rw`、`simp`、`grind` 等）在 VS Code 的 **Lean Infoview** 輔助下，把原始目標一步步拆解成更小的子目標，直到所有子目標都被已知條件或定理填滿。
3. **透過 `lean-minilib` 看清證明的骨架**
   本次實作使用的 `ccc-lean/lean-minilib` 不依賴龐大的 `Mathlib`，僅基於 Lean 4 核心（本次環境建置為 `leanprover/lean4:v4.36.0`）與精簡的基礎公理，涵蓋邏輯（`Minilib.Logic`）、初等數論（`Minilib.NumberTheory`）、費氏數列、實分析等模組。在這個精簡框架中，能直接看到定義是如何展開、定理是如何從最底層一步步組合出來的，不會被高度封裝的自動化黑盒子遮蔽。

---

## 2. 為何那樣就算「證明完畢」？

在 Lean 中，一份證明被判定為「完成」，不是因為看起來合理，而是因為通過了嚴格的**機械化形式驗算條件**：

1. **核心核查器（Kernel）型別檢查通過**
   雖然我們在撰寫時會使用各種策略（tactics）或請 AI 幫忙產生推導步驟，但最後決定證明是否有效的，只有體積小且高度可信的 **Lean 核心核查器（Kernel）**。只要核查器接受最終產生的證明項，就代表每一步推導都百分之百符合邏輯與型別規則，不可能出現計算跳步或隱藏漏洞。
2. **所有目標閉合（`No goals`）且沒有 `sorry`**
   在推導尚未完成時，VS Code 的 Lean Infoview 會列出所有尚未解決的目標（`⊢ ...`）；若暫時寫不出某段證明而填入 `sorry`，編譯器也會明確發出「declaration uses 'sorry'」警告。只有當所有子目標都消去（顯示 **`No goals`**）、檔案中完全沒有殘留 `sorry`、且執行 `lake build`（或 `lake env lean`）無錯誤通過編譯時，才算真正完成證明。
3. **公理依賴透明且受控**
   一個形式化證明是否有效，還取決於它背後預設了哪些公理。透過 `#print axioms <定理名稱>` 可以檢視該定理實際依賴的所有公理（`lean-minilib` 整個函式庫僅使用排中律 `em` 等極少數透明公理，甚至許多邏輯與數論定理完全不依賴額外公理）。確認沒有偷渡不一致假設後，這份證明就具備可重現、可離線驗證的確定性。

---

## 3. 本機環境建置與 AI 協作實作紀錄

### 環境建置步驟（Windows + VS Code + OpenCode）
1. **安裝工具鏈**：在 VS Code 安裝 `leanprover.lean4` 擴充功能，並安裝 Lean 版本管理工具 `elan`（`v4.5.0`），下載專案指定的工具鏈 `leanprover/lean4:v4.36.0`。
2. **取得並建置專案**：下載 `https://github.com/ccc-lean/lean-minilib.git`，執行 `lake build` 完成模組編譯，並透過 VS Code 的 **Lean Infoview** 觀察定理推導過程中的目標變化。

### 使用 AI 學習證明的體會
* **AI 負責草稿與語法翻譯，編譯器負責最終裁判**：AI 非常適合用來解釋策略語法、將數學直覺翻譯成 Lean 4 程式碼，以及解讀報錯訊息；但 AI 有時會寫出舊版 Lean 語法（例如參考教材與新版 Lean 4 的差異）或不存在的定理名稱。把 AI 產生的證明放進本機 Lean 環境跑過 `lake build` 與 Infoview 驗證，讓我深刻體會到**「AI 可以幫忙找路，但只有通過 Lean 核查器型別檢查才算數」**。

---

## 4. 參考資料
* `ccc-lean/lean-minilib`：https://github.com/ccc-lean/lean-minilib/
* `lean-minilib` 邏輯教材：https://ccc-lean.github.io/lean-minilib-books/book/html/Logic.html
* Lean 4 官方安裝與語言手冊：https://lean-lang.org/install/manual/