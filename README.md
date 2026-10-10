# Pokemon MCP Server

以 [FastMCP](https://github.com/jlowin/fastmcp) 實作的 Model Context Protocol (MCP) 伺服器，讓 AI 助手可以用**繁體中文**查詢寶可夢資料：基本資訊、升級招式、招式學習器、招式與特性說明。

資料收錄全國圖鑑 #0001–#1025，以本地 JSON 檔提供，不需要連外部 API。

## 提供的工具

| 工具 | 參數 | 說明 |
| --- | --- | --- |
| `GetBasicInfoTool` | `identifier` | 依編號或中文名查詢描述、屬性、分類、身高、體重、特性、進化資訊 |
| `GetLevelMovesTool` | `identifier`, `level`（選填） | 升級可學會的招式；指定等級時只回傳該等級的招式 |
| `GetLearnerMovesTool` | `identifier` | 可用招式學習器（TM）學會的招式 |
| `GetMoveDetailTool` | `move_name` | 招式的屬性、分類、威力、命中、說明 |
| `GetAbilityDetailTool` | `ability_name` | 特性說明與擁有該特性的寶可夢 |

`identifier` 可以是編號（如 `1001`）或中文名（如 `古簡蝸`）。

## 快速開始

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python pokemon_server.py   # SSE 伺服器，監聽 0.0.0.0:8001
```

### 測試

```bash
# 另開終端機；預設連 http://localhost:8001/sse
python test.py
POKEMON_MCP_URL=http://<host>:8001/sse python test.py
```

### 在 MCP Client 中設定

```json
{
  "mcpServers": {
    "pokemon": {
      "url": "http://localhost:8001/sse"
    }
  }
}
```

## 專案結構

```
pokemon_server.py   # MCP 伺服器與工具定義
Pokemon.py          # 資料載入與查詢函式
pokemon_data/       # 寶可夢、招式、特性 JSON 資料
test.py             # 用 FastMCP Client 呼叫工具的範例
```

## 授權

程式碼以 [MIT License](LICENSE) 釋出。

寶可夢相關名稱與資料的權利屬於 Nintendo / Creatures Inc. / GAME FREAK inc.，本專案僅供學習與非商業用途。
