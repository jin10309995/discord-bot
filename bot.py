"""
Discord 機器人 (單一檔案版)
功能:
  1. 基本斜線指令:/ping /help /userinfo /serverinfo
  2. 管理/審核:/kick /ban /timeout /clear、新成員歡迎訊息
  3. 小遊戲:/ooxx (井字遊戲)、/2048

啟動前請參考 README.md 設定 .env 與機器人權限。
"""

import os
import random
import datetime

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# 初始化
# ---------------------------------------------------------------------------
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("GUILD_ID")  # 字串或 None

intents = discord.Intents.default()
intents.message_content = True  # 需在 Developer Portal 開啟 MESSAGE CONTENT INTENT
intents.members = True          # 需在 Developer Portal 開啟 SERVER MEMBERS INTENT

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    # 同步斜線指令:有 GUILD_ID 就對該伺服器即時同步,否則全域同步
    try:
        if GUILD_ID:
            guild = discord.Object(id=int(GUILD_ID))
            bot.tree.copy_global_to(guild=guild)
            synced = await bot.tree.sync(guild=guild)
        else:
            synced = await bot.tree.sync()
        print(f"已同步 {len(synced)} 個斜線指令。")
    except Exception as e:
        print(f"指令同步失敗:{e}")

    print(f"已登入:{bot.user} (ID: {bot.user.id})")
    print("------")


# 全域錯誤處理:權限不足等情況回覆友善訊息
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        msg = "❌ 你沒有執行這個指令的權限。"
    elif isinstance(error, app_commands.BotMissingPermissions):
        msg = "❌ 機器人缺少必要權限,請檢查機器人的身分組設定。"
    elif isinstance(error, app_commands.CommandOnCooldown):
        msg = f"⏳ 指令冷卻中,請稍後再試 ({error.retry_after:.1f} 秒)。"
    else:
        msg = f"⚠️ 發生錯誤:{error}"

    if interaction.response.is_done():
        await interaction.followup.send(msg, ephemeral=True)
    else:
        await interaction.response.send_message(msg, ephemeral=True)


# ---------------------------------------------------------------------------
# 1. 基本斜線指令
# ---------------------------------------------------------------------------
@bot.tree.command(name="ping", description="顯示機器人延遲")
async def ping(interaction: discord.Interaction):
    latency_ms = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong! 延遲 {latency_ms} ms")


@bot.tree.command(name="help", description="列出所有可用指令")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📖 指令清單",
        description="以下是這個機器人支援的所有指令",
        color=discord.Color.blurple(),
    )
    embed.add_field(
        name="🔧 基本",
        value="`/ping` 延遲\n`/help` 指令清單\n`/userinfo` 使用者資訊\n`/serverinfo` 伺服器資訊",
        inline=False,
    )
    embed.add_field(
        name="🛡️ 管理/審核",
        value="`/kick` 踢人\n`/ban` 封鎖\n`/timeout` 禁言\n`/clear` 批次刪訊息",
        inline=False,
    )
    embed.add_field(
        name="🎮 小遊戲",
        value="`/ooxx` 井字遊戲\n`/2048` 2048",
        inline=False,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="userinfo", description="顯示使用者資訊")
@app_commands.describe(member="要查詢的成員 (預設為自己)")
async def userinfo(interaction: discord.Interaction, member: discord.Member = None):
    member = member or interaction.user
    embed = discord.Embed(title=f"👤 {member}", color=member.color)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="ID", value=member.id, inline=False)
    embed.add_field(
        name="加入伺服器",
        value=discord.utils.format_dt(member.joined_at, "F") if member.joined_at else "未知",
        inline=False,
    )
    embed.add_field(
        name="帳號建立",
        value=discord.utils.format_dt(member.created_at, "F"),
        inline=False,
    )
    roles = [r.mention for r in member.roles if r.name != "@everyone"]
    embed.add_field(
        name=f"身分組 ({len(roles)})",
        value=" ".join(roles) if roles else "無",
        inline=False,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="serverinfo", description="顯示伺服器資訊")
async def serverinfo(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(title=f"🏠 {guild.name}", color=discord.Color.green())
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="伺服器 ID", value=guild.id, inline=False)
    embed.add_field(name="擁有者", value=guild.owner.mention if guild.owner else "未知", inline=True)
    embed.add_field(name="成員數", value=guild.member_count, inline=True)
    embed.add_field(name="頻道數", value=len(guild.channels), inline=True)
    embed.add_field(
        name="建立時間",
        value=discord.utils.format_dt(guild.created_at, "F"),
        inline=False,
    )
    await interaction.response.send_message(embed=embed)


# ---------------------------------------------------------------------------
# 2. 管理 / 審核
# ---------------------------------------------------------------------------
@bot.tree.command(name="kick", description="把成員踢出伺服器")
@app_commands.describe(member="要踢的成員", reason="原因 (選填)")
@app_commands.checks.has_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "未提供原因"):
    await member.kick(reason=reason)
    await interaction.response.send_message(f"👢 已將 {member} 踢出伺服器。原因:{reason}")


@bot.tree.command(name="ban", description="封鎖成員")
@app_commands.describe(member="要封鎖的成員", reason="原因 (選填)")
@app_commands.checks.has_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "未提供原因"):
    await member.ban(reason=reason)
    await interaction.response.send_message(f"🔨 已封鎖 {member}。原因:{reason}")


@bot.tree.command(name="timeout", description="禁言 (逾時) 成員一段時間")
@app_commands.describe(member="要禁言的成員", minutes="禁言分鐘數", reason="原因 (選填)")
@app_commands.checks.has_permissions(moderate_members=True)
async def timeout(interaction: discord.Interaction, member: discord.Member, minutes: int, reason: str = "未提供原因"):
    duration = datetime.timedelta(minutes=minutes)
    await member.timeout(duration, reason=reason)
    await interaction.response.send_message(f"🔇 已禁言 {member} {minutes} 分鐘。原因:{reason}")


@bot.tree.command(name="clear", description="批次刪除目前頻道的訊息")
@app_commands.describe(amount="要刪除的訊息數量 (1-100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: app_commands.Range[int, 1, 100]):
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"🧹 已刪除 {len(deleted)} 則訊息。", ephemeral=True)


@bot.event
async def on_member_join(member: discord.Member):
    # 在系統頻道發歡迎訊息;若無系統頻道則略過
    channel = member.guild.system_channel
    if channel and channel.permissions_for(member.guild.me).send_messages:
        await channel.send(f"🎉 歡迎 {member.mention} 加入 **{member.guild.name}**!")


# ---------------------------------------------------------------------------
# 3a. 小遊戲:OOXX (井字遊戲)
# ---------------------------------------------------------------------------
class TicTacToeButton(discord.ui.Button):
    def __init__(self, x: int, y: int):
        # row 用來排版成 3 列
        super().__init__(style=discord.ButtonStyle.secondary, label="​", row=y)
        self.x = x
        self.y = y

    async def callback(self, interaction: discord.Interaction):
        view: "TicTacToeView" = self.view

        # 檢查是否輪到這位玩家
        if interaction.user != view.current_player:
            await interaction.response.send_message("還沒輪到你,或你不是這局的玩家。", ephemeral=True)
            return

        # 標記棋子
        if view.current_player == view.player_x:
            self.style = discord.ButtonStyle.danger
            self.label = "X"
            view.board[self.y][self.x] = "X"
            view.current_player = view.player_o
            mark = "X"
        else:
            self.style = discord.ButtonStyle.success
            self.label = "O"
            view.board[self.y][self.x] = "O"
            view.current_player = view.player_x
            mark = "O"
        self.disabled = True

        winner = view.check_winner()
        if winner:
            content = f"🎉 玩家 **{mark}** ({interaction.user.mention}) 獲勝!"
            view.disable_all()
            view.stop()
        elif view.is_full():
            content = "🤝 平手!"
            view.disable_all()
            view.stop()
        else:
            content = f"輪到 {view.current_player.mention}({'X' if view.current_player == view.player_x else 'O'})"

        await interaction.response.edit_message(content=content, view=view)


class TicTacToeView(discord.ui.View):
    def __init__(self, player_x: discord.Member, player_o: discord.Member):
        super().__init__(timeout=300)
        self.player_x = player_x
        self.player_o = player_o
        self.current_player = player_x
        self.board = [["" for _ in range(3)] for _ in range(3)]
        for y in range(3):
            for x in range(3):
                self.add_item(TicTacToeButton(x, y))

    def check_winner(self):
        b = self.board
        lines = []
        lines.extend(b)                                   # 三橫
        lines.extend([[b[r][c] for r in range(3)] for c in range(3)])  # 三直
        lines.append([b[i][i] for i in range(3)])         # 左上到右下
        lines.append([b[i][2 - i] for i in range(3)])     # 右上到左下
        for line in lines:
            if line[0] and line[0] == line[1] == line[2]:
                return line[0]
        return None

    def is_full(self):
        return all(cell for row in self.board for cell in row)

    def disable_all(self):
        for child in self.children:
            child.disabled = True


@bot.tree.command(name="ooxx", description="跟另一位玩家玩井字遊戲 (OOXX)")
@app_commands.describe(opponent="對手")
async def ooxx(interaction: discord.Interaction, opponent: discord.Member):
    if opponent.bot:
        await interaction.response.send_message("不能跟機器人對戰喔。", ephemeral=True)
        return
    if opponent == interaction.user:
        await interaction.response.send_message("不能跟自己對戰喔。", ephemeral=True)
        return

    view = TicTacToeView(player_x=interaction.user, player_o=opponent)
    await interaction.response.send_message(
        f"⭕❌ 井字遊戲開始!\n{interaction.user.mention}(X) vs {opponent.mention}(O)\n"
        f"輪到 {interaction.user.mention}(X)",
        view=view,
    )


# ---------------------------------------------------------------------------
# 3b. 小遊戲:2048
# ---------------------------------------------------------------------------
class Game2048:
    """純邏輯:4x4 盤面的滑動、合併、生成新數字。"""

    SIZE = 4

    def __init__(self):
        self.grid = [[0] * self.SIZE for _ in range(self.SIZE)]
        self.score = 0
        self.add_tile()
        self.add_tile()

    def add_tile(self):
        empty = [(r, c) for r in range(self.SIZE) for c in range(self.SIZE) if self.grid[r][c] == 0]
        if empty:
            r, c = random.choice(empty)
            self.grid[r][c] = 4 if random.random() < 0.1 else 2

    def _compress_merge(self, row):
        """把一列往左滑動 + 合併,回傳新列。"""
        nums = [n for n in row if n != 0]
        merged = []
        i = 0
        while i < len(nums):
            if i + 1 < len(nums) and nums[i] == nums[i + 1]:
                merged.append(nums[i] * 2)
                self.score += nums[i] * 2
                i += 2
            else:
                merged.append(nums[i])
                i += 1
        merged += [0] * (self.SIZE - len(merged))
        return merged

    def move(self, direction: str) -> bool:
        """direction: left/right/up/down。回傳盤面是否有變動。"""
        before = [row[:] for row in self.grid]

        if direction in ("left", "right"):
            for r in range(self.SIZE):
                row = self.grid[r][:]
                if direction == "right":
                    row.reverse()
                row = self._compress_merge(row)
                if direction == "right":
                    row.reverse()
                self.grid[r] = row
        else:  # up / down
            for c in range(self.SIZE):
                col = [self.grid[r][c] for r in range(self.SIZE)]
                if direction == "down":
                    col.reverse()
                col = self._compress_merge(col)
                if direction == "down":
                    col.reverse()
                for r in range(self.SIZE):
                    self.grid[r][c] = col[r]

        changed = self.grid != before
        if changed:
            self.add_tile()
        return changed

    def has_won(self):
        return any(cell >= 2048 for row in self.grid for cell in row)

    def can_move(self):
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if self.grid[r][c] == 0:
                    return True
                if c + 1 < self.SIZE and self.grid[r][c] == self.grid[r][c + 1]:
                    return True
                if r + 1 < self.SIZE and self.grid[r][c] == self.grid[r + 1][c]:
                    return True
        return False

    def render(self) -> str:
        rows = []
        for row in self.grid:
            cells = [f"{n:^5}" if n else "  .  " for n in row]
            rows.append("|".join(cells))
        return "```\n" + "\n".join(rows) + "\n```"


class Game2048View(discord.ui.View):
    def __init__(self, owner: discord.Member):
        super().__init__(timeout=300)
        self.owner = owner
        self.game = Game2048()

    def make_embed(self, extra: str = "") -> discord.Embed:
        embed = discord.Embed(title="🎮 2048", color=discord.Color.orange())
        embed.description = self.game.render()
        embed.add_field(name="分數", value=str(self.game.score))
        if extra:
            embed.set_footer(text=extra)
        return embed

    async def handle_move(self, interaction: discord.Interaction, direction: str):
        if interaction.user != self.owner:
            await interaction.response.send_message("這不是你的遊戲喔,用 /2048 開一局自己的。", ephemeral=True)
            return

        self.game.move(direction)

        if self.game.has_won():
            self.disable_all()
            self.stop()
            await interaction.response.edit_message(embed=self.make_embed("🎉 你達成 2048,獲勝!"), view=self)
            return

        if not self.game.can_move():
            self.disable_all()
            self.stop()
            await interaction.response.edit_message(embed=self.make_embed("💀 無步可走,遊戲結束!"), view=self)
            return

        await interaction.response.edit_message(embed=self.make_embed(), view=self)

    def disable_all(self):
        for child in self.children:
            child.disabled = True

    @discord.ui.button(emoji="⬆️", style=discord.ButtonStyle.primary, row=0)
    async def up(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.handle_move(interaction, "up")

    @discord.ui.button(emoji="⬅️", style=discord.ButtonStyle.primary, row=1)
    async def left(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.handle_move(interaction, "left")

    @discord.ui.button(emoji="➡️", style=discord.ButtonStyle.primary, row=1)
    async def right(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.handle_move(interaction, "right")

    @discord.ui.button(emoji="⬇️", style=discord.ButtonStyle.primary, row=2)
    async def down(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.handle_move(interaction, "down")


@bot.tree.command(name="2048", description="玩一局 2048")
async def play_2048(interaction: discord.Interaction):
    view = Game2048View(owner=interaction.user)
    await interaction.response.send_message(embed=view.make_embed("用下方按鈕移動方塊"), view=view)


# ---------------------------------------------------------------------------
# 啟動
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("找不到 DISCORD_TOKEN,請先複製 .env.example 為 .env 並填入 Token。")
    bot.run(TOKEN)
