import os
import logging
from telegram import (
    Update, ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)
from database import (
    init_db, register_user, get_user, save_draw, get_latest_draw,
    get_draws, get_draw_by_period, get_user_count
)
from draw_source import fetch_latest_draw

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO
)
log = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ADMIN_IDS = {
    int(value.strip())
    for value in os.getenv("ADMIN_IDS", "").split(",")
    if value.strip().isdigit()
}
ADMIN_CONTACT = os.getenv("ADMIN_CONTACT", "https://t.me/kpilx").strip()
if ADMIN_CONTACT and not ADMIN_CONTACT.startswith(("https://t.me/", "http://", "https://")):
    ADMIN_CONTACT = "https://t.me/" + ADMIN_CONTACT.lstrip("@")

MENU = ReplyKeyboardMarkup(
    [
        [KeyboardButton("🏠 首页"), KeyboardButton("🎯 最新开奖")],
        [KeyboardButton("📊 开奖历史"), KeyboardButton("🔎 期号查询")],
        [KeyboardButton("📈 开奖统计"), KeyboardButton("👤 个人资料")],
        [KeyboardButton("💳 人工充值"), KeyboardButton("💸 人工提现")],
        [KeyboardButton("👨‍💻 联系管理员")],
    ],
    resize_keyboard=True,
    is_persistent=True
)

def admin_link_keyboard():
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("联系管理员 @kpilx", url=ADMIN_CONTACT)
    ]])

def format_draw(row):
    if not row:
        return "暂时没有开奖数据。请稍后再试，或联系管理员检查开奖数据接口。"
    period, numbers, total, draw_time = row
    nums = " + ".join(numbers.split(","))
    return (
        f"🎯 第 {period} 期\n"
        f"开奖结果：{nums}\n"
        f"和值：{total}\n"
        f"开奖时间：{draw_time or '未提供'}"
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_user(user.id, user.username or "", user.full_name or "")
    text = (
        f"你好，{user.first_name or '朋友'}！欢迎使用 PC28 开奖查询机器人。\n\n"
        "请选择下方菜单：\n"
        "🎯 最新开奖｜📊 开奖历史｜🔎 期号查询\n"
        "📈 开奖统计｜👤 个人资料\n"
        "💳 人工充值、💸 人工提现及其他问题请直接联系管理员。\n\n"
        "提示：本机器人提供开奖信息查询，不处理资金或投注。"
    )
    await update.message.reply_text(text, reply_markup=MENU)

async def home(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def latest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(format_draw(get_latest_draw()), reply_markup=MENU)

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = get_draws(10)
    if not rows:
        text = "目前还没有历史开奖数据。"
    else:
        text = "📊 最近开奖历史\n\n" + "\n\n".join(format_draw(row) for row in rows)
    await update.message.reply_text(text, reply_markup=MENU)

async def period_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("用法：/period 期号\n例如：/period 123456")
        return
    row = get_draw_by_period(context.args[0])
    await update.message.reply_text(format_draw(row), reply_markup=MENU)

async def period_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["awaiting_period"] = True
    await update.message.reply_text("请输入要查询的期号：", reply_markup=MENU)

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = get_draws(100)
    if not rows:
        await update.message.reply_text("暂无开奖数据，暂时无法统计。", reply_markup=MENU)
        return
    totals = [row[2] for row in rows]
    big = sum(1 for n in totals if n >= 14)
    small = sum(1 for n in totals if n <= 13)
    odd = sum(1 for n in totals if n % 2 == 1)
    even = len(totals) - odd
    text = (
        f"📈 最近 {len(totals)} 期开奖统计\n\n"
        f"大（和值≥14）：{big} 次\n"
        f"小（和值≤13）：{small} 次\n"
        f"单：{odd} 次\n"
        f"双：{even} 次\n\n"
        "统计仅根据机器人已保存的开奖数据计算。"
    )
    await update.message.reply_text(text, reply_markup=MENU)

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    row = get_user(user.id)
    joined = row[3] if row else "未知"
    text = (
        "👤 个人资料\n\n"
        f"姓名：{user.full_name or '未设置'}\n"
        f"用户名：@{user.username}" if user.username else
        f"姓名：{user.full_name or '未设置'}\n用户名：未设置"
    )
    text += f"\n用户ID：{user.id}\n注册时间：{joined}"
    await update.message.reply_text(text, reply_markup=MENU)

async def contact_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "请点击下方按钮，直接联系管理员 @kpilx。",
        reply_markup=admin_link_keyboard()
    )

async def admin_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("此命令仅管理员可用。")
        return
    await update.message.reply_text(f"当前注册用户数：{get_user_count()}")

async def admin_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("此命令仅管理员可用。")
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("用法：/user 用户ID")
        return
    row = get_user(int(context.args[0]))
    if not row:
        await update.message.reply_text("没有找到该用户。")
        return
    uid, username, full_name, joined = row
    await update.message.reply_text(
        f"用户ID：{uid}\n用户名：@{username or '未设置'}\n"
        f"姓名：{full_name or '未设置'}\n注册时间：{joined}"
    )

async def sync_draw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("此命令仅管理员可用。")
        return
    try:
        draw = await fetch_latest_draw()
        if not draw:
            await update.message.reply_text("接口没有返回可识别的开奖数据，请检查 PC28_API_URL。")
            return
        save_draw(*draw)
        await update.message.reply_text("✅ 开奖数据同步成功：\n\n" + format_draw(get_latest_draw()))
    except Exception as exc:
        log.exception("开奖同步失败")
        await update.message.reply_text(f"同步失败：{type(exc).__name__}: {exc}")

async def text_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    text = (message.text or "").strip()

    if context.user_data.get("awaiting_period"):
        context.user_data["awaiting_period"] = False
        row = get_draw_by_period(text)
        await message.reply_text(format_draw(row), reply_markup=MENU)
        return

    actions = {
        "🏠 首页": home,
        "🎯 最新开奖": latest,
        "📊 开奖历史": history,
        "🔎 期号查询": period_button,
        "📈 开奖统计": stats,
        "👤 个人资料": profile,
        "💳 人工充值": contact_admin,
        "💸 人工提现": contact_admin,
        "👨‍💻 联系管理员": contact_admin,
    }
    handler = actions.get(text)
    if handler:
        await handler(update, context)
    else:
        await message.reply_text("请使用下方菜单，或发送 /help 查看命令。", reply_markup=MENU)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "可用命令：\n"
        "/start - 打开首页\n"
        "/latest - 最新开奖\n"
        "/history - 最近开奖历史\n"
        "/period 期号 - 查询指定期号\n"
        "/stats - 开奖统计\n"
        "/me - 个人资料\n\n"
        "管理员命令：\n"
        "/users - 注册用户数量\n"
        "/user 用户ID - 查询用户\n"
        "/sync - 手动同步开奖\n\n"
        "人工充值、人工提现均为联系管理员入口；机器人不接收或处理资金、投注。",
        reply_markup=MENU
    )

def main():
    if not TOKEN:
        raise RuntimeError("环境变量 TELEGRAM_BOT_TOKEN 未设置")
    init_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("latest", latest))
    app.add_handler(CommandHandler("history", history))
    app.add_handler(CommandHandler("period", period_command))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("me", profile))
    app.add_handler(CommandHandler("users", admin_users))
    app.add_handler(CommandHandler("user", admin_user))
    app.add_handler(CommandHandler("sync", sync_draw))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_router))
    log.info("PC28 查询机器人启动成功")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
