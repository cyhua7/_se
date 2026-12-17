# AI 原創角色動態故事與設定集生成器 (OC Lore Studio)

輸入靈感關鍵字與多選風格標籤，一鍵透過 **Gemini API** 生成流暢的繁體中文原創角色（OC）背景故事與英文繪圖 Prompt，支援「AI 即時生成立繪」與「本地上傳立繪」雙模式預覽，並內建瀏覽器 `localStorage` **歷史角色牆** 與一鍵 **Markdown 匯出** 功能。



## ✨ 功能特色

* **多樣化風格設定**：提供 16 種常見原創角色風格標籤（奇幻、黑暗奇幻、劍與魔法、東方仙俠、和風妖怪、賽博龐克、蒸氣龐克、末日廢土、都市異能、校園、復古宮廷、偵探懸疑、日系動漫、水彩插畫、厚塗概念圖、哥德風），支援**多選混搭**與**自訂風格輸入**。
* **AI 繁體中文角色設定生成**：串接 Google Gemini API（預設使用 `gemini-3.5-flash-lite`），自動產出角色基本檔案、外觀摘要、繁體中文背景故事與英文繪圖 Prompt。
* **高穩定性備援機制**：
  * 內建 API 錯誤自動重試與備援模型切換（優先 `gemini-3.5-flash-lite`，若遇 `503` / `429` 自動切換至 `gemini-3.8-flash`）。
  * 若未設定 API Key 或所有模型皆暫時過載，自動切換為「離線範例模式（Mock Fallback）」，確保頁面仍可正常操作與展示。
* **雙模式角色立繪展示**：
  * **AI 生成立繪**：透過 Pollinations.ai 依據英文 `image_prompt` 即時生成角色立繪。
  * **上傳立繪**：支援直接從電腦上傳圖片（如 Colab Stable Diffusion 或手繪作品）即時預覽，作為免費生圖 API 忙碌或冷卻時的完美備案。
* **歷史角色牆（LocalStorage）**：自動在瀏覽器保存過往生成的角色紀錄與縮圖，支援一鍵「載入」重現角色設定卡、單筆「刪除」或「清空紀錄」。
* **便利匯出與複製**：支援一鍵複製英文繪圖 Prompt，以及一鍵下載完整的 `.md` 角色設定集檔案。

## 🛠️ 技術架構

* **後端框架**：FastAPI、Uvicorn、Pydantic
* **模板與前端**：Jinja2、HTML5、CSS3、Vanilla JavaScript (`localStorage`)
* **AI 文字生成**：Google Gemini API (`google-genai`)
* **AI 圖像生成**：Pollinations.ai（公開免費端點）
* **環境管理**：`python-dotenv`
* **雲端部署**：Render (Web Service)

## 📂 專案結構

```text
oc-lore-generator/
├── main.py              # FastAPI 主程式與 API 路由
├── llm_module.py        # Gemini API 呼叫、重試、備援切換與 Fallback 邏輯
├── image_module.py      # AI 立繪 URL 組合（Pollinations.ai）
├── exporter.py          # Markdown 設定卡匯出模組
├── templates/
│   └── index.html       # 前端頁面、歷史角色牆與互動邏輯
├── static/
│   └── style.css        # 介面樣式表（低飽和度極簡風格）
├── .env.example         # 環境變數範例檔
├── .env                 # 本地環境變數（已由 .gitignore 排除）
└── requirements.txt     # Python 套件清單
```

## 🚀 本地安裝與啟動步驟

### 1. 建立並啟用虛擬環境

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

*(macOS / Linux 請使用 `source .venv/bin/activate`)*

### 2. 安裝相依套件

```powershell
pip install -r requirements.txt
```

### 3. 設定環境變數

複製 `.env.example` 並重新命名為 `.env`，填入你的 Google AI Studio API Key：

```env
GEMINI_API_KEY=你的_GEMINI_API_KEY
GEMINI_MODEL=gemini-3.5-flash-lite
```

> **安全提醒**：`.env` 已列入 `.gitignore`，請務必確認不會將金鑰推上公開的 GitHub 儲存庫。

### 4. 啟動伺服器

```powershell
uvicorn main:app --reload --port 8000
```

啟動後，打開瀏覽器前往 `http://127.0.0.1:8000` 即可開始使用。

## ☁️ 雲端部署（Render）

本專案支援直接部署至 [Render](https://render.com/) Web Service：

* **Language**：`Python 3`
* **Root Directory**：`06/oc-lore-generator`
* **Build Command**：`pip install -r requirements.txt`
* **Start Command**：`uvicorn main:app --host 0.0.0.0 --port $PORT`
* **Environment Variables**：於平台後台手動新增 `GEMINI_API_KEY` 與 `GEMINI_MODEL`（`gemini-3.5-flash-lite`）。
* **Link**：https://oc-lore-generator.onrender.com/

> *提示：Render 免費方案在閒置一段時間後會進入休眠，初次喚醒約需 30～50 秒。*

## 💡 常見問題

1. **按下「AI 生成立繪」出現蜜蜂提醒圖（Rate Limit / Busy）怎麼辦？**
   Pollinations.ai 免費端點在短時間內請求過於頻繁或尖峰時段會進入冷卻，回傳提示圖片。請等待約 1 分鐘後再試，或直接點擊 **「上傳立繪」** 套用本地準備好的角色圖片。

2. **右上角顯示「離線範例」怎麼辦？**
   請確認 `.env` 或雲端環境變數中的 `GEMINI_API_KEY` 是否正確填寫；若遇 Gemini API 暫時高負載（`503 UNAVAILABLE`），可稍候幾十秒再重新點擊「生成設定」。

## 🔮 未來擴充方向

* 支援局部重新生成（單獨重寫背景故事或英文 Prompt）。
* 預留串接 Google Colab Stable Diffusion（`diffusers`）或 Imagen API，提供更穩定且風格可控的立繪生成。