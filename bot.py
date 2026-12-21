import os
import logging
from datetime import datetime, timedelta, timezone

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from database import init_db, register_user, get_user, list_users, save_draw, get_recent_draws, get_draw_by_period
from draw_source import fetch_latest_draw
from history_image import make_history_image

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()}
TZ = timezone(timedelta(hours=8))

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    register_user(u.id, u.username or "", u.full_name or "")
    await update.message.reply_text(
        f"你好，{u.first_name}！账号已创建。\n\n"
        "可用命令：\n"
        "/latest - 最新开奖数据\n"
        "/history - 最近3天开奖历史图片\n"
        "/me - 查看自己的资料\n"
        "/help - 使用说明"
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "本机器人提供开奖数据查询、历史记录图片和基础账号管理。\n"
        "不提供投注、赔率结算、资金充值/提现或输赢计算功能。"
    )

async def me(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    row = get_user(u.id)
    if not row:
        register_user(u.id, u.username or "", u.full_name or "")
        row = get_user(u.id)
    await update.message.reply_text(
        f"个人资料\n用户ID：{row['user_id']}\n"
        f"用户名：@{row['username'] or '未设置'}\n"
        f"注册时间：{row['created_at']}"
    )

async def latest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        draw = await fetch_latest_draw()
        if not draw:
            await update.message.reply_text("暂时无法获取开奖数据，请检查数据源配置。")
            return
        save_draw(draw["period"], draw["numbers"], draw["source_time"])
        nums = draw["numbers"]
        total = sum(nums)
        size = "大" if total >= 14 else "小"
        parity = "单" if total % 2 else "双"
        await update.message.reply_text(
            f"加拿大PC28数据\n期号：{draw['period']}\n"
            f"号码：{' + '.join(map(str, nums))}\n和值：{total}（{size}{parity}）\n"
            f"数据时间：{draw['source_time']}"
        )
    except Exception:
        log.exception("latest draw failed")
        await update.message.reply_text("获取开奖数据失败，请稍后再试。")

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = get_recent_draws(days=3, limit=100)
    if not rows:
        await update.message.reply_text("最近3天暂无已保存的开奖数据。")
        return
    image_path = make_history_image(rows)
    with open(image_path, "rb") as f:
        await update.message.reply_photo(photo=f, caption="最近3天开奖历史")
    try:
        os.remove(image_path)
    except OSError:
        pass

async def admin_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("无权使用此命令。")
        return
    rows = list_users(limit=100)
    if not rows:
        await update.message.reply_text("暂无注册用户。")
        return
    lines = ["用户列表（最多显示100人）"]
    for r in rows:
        lines.append(f"{r['user_id']} | @{r['username'] or '未设置'} | {r['full_name'] or '-'}")
    await update.message.reply_text("\n".join(lines)[:4000])

async def admin_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("无权使用此命令。")
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("用法：/user 用户ID")
        return
    row = get_user(int(context.args[0]))
    if not row:
        await update.message.reply_text("未找到该用户。")
        return
    draws = get_recent_draws(days=3, limit=20)
    await update.message.reply_text(
        f"用户资料\nID：{row['user_id']}\n用户名：@{row['username'] or '未设置'}\n"
        f"姓名：{row['full_name'] or '-'}\n注册时间：{row['created_at']}\n"
        f"系统最近3天保存开奖数：{len(draws)}"
    )

async def sync(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("无权使用此命令。")
        return
    try:
        draw = await fetch_latest_draw()
        if not draw:
            await update.message.reply_text("数据源暂时没有返回有效开奖。")
            return
        save_draw(draw["period"], draw["numbers"], draw["source_time"])
        await update.message.reply_text(f"已同步期号 {draw['period']}。")
    except Exception:
        log.exception("sync failed")
        await update.message.reply_text("同步失败，请检查API地址和数据格式。")

def main():
    if not TOKEN:
        raise RuntimeError("请在环境变量 TELEGRAM_BOT_TOKEN 中设置机器人Token")
    init_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("me", me))
    app.add_handler(CommandHandler("latest", latest))
    app.add_handler(CommandHandler("history", history))
    app.add_handler(CommandHandler("users", admin_users))
    app.add_handler(CommandHandler("user", admin_user))
    app.add_handler(CommandHandler("sync", sync))
    app.run_polling()

if __name__ == "__main__":
    main()
