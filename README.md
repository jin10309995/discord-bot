# Discord 機器人 (Python)

單一檔案的 Discord 機器人,包含斜線指令、管理/審核功能,以及小遊戲(井字遊戲、2048)。介面文字全為繁體中文。

## 功能

| 類別 | 指令 | 說明 |
|------|------|------|
| 基本 | `/ping` | 顯示機器人延遲 |
| 基本 | `/help` | 列出所有指令 |
| 基本 | `/userinfo [成員]` | 顯示使用者資訊 |
| 基本 | `/serverinfo` | 顯示伺服器資訊 |
| 管理 | `/kick 成員 [原因]` | 踢人(需 `kick_members` 權限) |
| 管理 | `/ban 成員 [原因]` | 封鎖(需 `ban_members` 權限) |
| 管理 | `/timeout 成員 分鐘 [原因]` | 禁言(需 `moderate_members` 權限) |
| 管理 | `/clear 數量` | 批次刪訊息(需 `manage_messages` 權限) |
| 遊戲 | `/ooxx 對手` | 雙人井字遊戲 |
| 遊戲 | `/2048` | 單人 2048 |

另外:新成員加入時會在系統頻道自動發歡迎訊息。

## 安裝步驟

### 1. 安裝套件
```powershell
pip install -r requirements.txt
```

### 2. 建立 Discord 應用程式 / 機器人
1. 前往 [Discord Developer Portal](https://discord.com/developers/applications),點 **New Application**。
2. 左側選 **Bot** → **Reset Token** → 複製 Token。
3. 在 Bot 頁面開啟兩個 **Privileged Gateway Intents**:
   - ✅ **SERVER MEMBERS INTENT**
   - ✅ **MESSAGE CONTENT INTENT**

### 3. 設定環境變數
複製 `.env.example` 為 `.env`,填入你的 Token:
```powershell
Copy-Item .env.example .env
```
編輯 `.env`:
```
DISCORD_TOKEN=你的機器人TOKEN
GUILD_ID=你的測試伺服器ID   # 選填,填了指令會立即同步
```
> 取得伺服器 ID:Discord 設定 → 進階 → 打開「開發者模式」,對伺服器圖示按右鍵 → 複製伺服器 ID。

### 4. 邀請機器人進伺服器
在 Developer Portal → **OAuth2** → **URL Generator**:
- **SCOPES**:勾選 `bot` 與 `applications.commands`
- **BOT PERMISSIONS**:勾選 `Kick Members`、`Ban Members`、`Moderate Members`、`Manage Messages`、`Send Messages`、`Read Message History`

複製產生的網址,在瀏覽器開啟並邀請機器人加入你的伺服器。

### 5. 啟動
```powershell
python bot.py
```
看到 `已登入: ...` 與 `已同步 N 個斜線指令。` 就代表成功。到伺服器輸入 `/` 就會看到指令清單。

## 備註
- 若 `GUILD_ID` 留空,會做「全域同步」,新指令可能要等最多 1 小時才出現;建議開發時填測試伺服器 ID。
- 之後若想加 AI 對話,建議串接 Anthropic Claude API(最新模型如 Opus 4.8 / Sonnet 4.6)。
