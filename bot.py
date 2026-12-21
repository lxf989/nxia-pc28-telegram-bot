# bot.py

import os
import asyncio
import logging

from telegram import (
    Update,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from database import (
    init_db,
    register_user,
    get_user,
    get_latest_draw,
    get_draw_history,
    save_draw,
    change_points,
)

from draw_source import fetch_draws
from betting import place_bet, get_bet_history
from settlement import settle_period
from admin import is_admin, user_list, admin_stats

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

CONTACT = "https://t.me/kpilx"


PLAYER_KEYBOARD = [
    ["🎲 最新开奖", "📊 开奖历史"],
    ["🔎 期号查询", "📈 开奖统计"],
    ["💰 我的积分", "🎯 模拟下注"],
    ["📋 我的记录", "📖 玩法赔率"],
    ["💳 人工充值", "💸 人工提现"],
    ["👨‍💻 联系管理员"],
]

ADMIN_KEYBOARD = PLAYER_KEYBOARD + [
    ["🛠 管理员中心"],
    ["👥 玩家列表", "📊 玩家统计"],
]


def get_keyboard(user_id):
    if is_admin(user_id):
        return ReplyKeyboardMarkup(
            ADMIN_KEYBOARD,
            resize_keyboard=True
        )

    return ReplyKeyboardMarkup(
        PLAYER_KEYBOARD,
        resize_keyboard=True
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    register_user(
        user.id,
        user.username,
        user.full_name
    )

    if is_admin(user.id):
        message = (
            "👑 管理员中心\n\n"
            "欢迎回来，管理员！\n"
            "你可以管理玩家的娱乐虚拟积分。"
        )
    else:
        message = (
            "🎮 PC28 娱乐模拟机器人\n\n"
            "欢迎使用！\n"
            "这里使用不可兑换现金的娱乐虚拟积分。\n\n"
            "请选择下面的功能。"
        )

    await update.message.reply_text(
        message,
        reply_markup=get_keyboard(user.id)
    )


async def latest_draw(update, context):
    draw = get_latest_draw()

    if not draw:
        await update.message.reply_text(
            "暂时没有开奖数据，请稍后再试。"
        )
        return

    await update.message.reply_text(
        f"🎲 最新开奖\n\n"
        f"{draw['n1']}+{draw['n2']}+{draw['n3']}={draw['total']}"
    )


async def history(update, context):
    records = get_draw_history(20)

    if not records:
        await update.message.reply_text("暂无开奖历史。")
        return

    lines = ["📊 开奖历史\n"]

    for item in records:
        lines.append(
            f"{item['n1']}+{item['n2']}+{item['n3']}={item['total']}"
        )

    await update.message.reply_text("\n".join(lines))


async def query_period(update, context):
    if not context.args:
        await update.message.reply_text(
            "使用方法：/period 期号"
        )
        return

    period = context.args[0]

    records = get_draw_history(100)

    for item in records:
        if str(item["period"]) == period:
            await update.message.reply_text(
                f"期号：{period}\n"
                f"{item['n1']}+{item['n2']}+{item['n3']}={item['total']}"
            )
            return

    await update.message.reply_text("没有找到这个期号。")


async def my_points(update, context):
    user = get_user(update.effective_user.id)

    if not user:
        await update.message.reply_text("请先发送 /start。")
        return

    await update.message.reply_text(
        f"💰 我的娱乐虚拟积分\n\n"
        f"当前积分：{user['points']}"
    )


async def bet_command(update, context):
    if len(context.args) < 4:
        await update.message.reply_text(
            "模拟下注格式：\n"
            "/bet 期号 玩法 内容 积分\n\n"
            "例如：\n"
            "/bet 20261221001 大 大 100"
        )
        return

    period = context.args[0]
    bet_type = context.args[1]
    bet_value = context.args[2]

    try:
        amount = int(context.args[3])
    except ValueError:
        await update.message.reply_text("积分必须是整数。")
        return

    success, message = place_bet(
        update.effective_user.id,
        period,
        bet_type,
        bet_value,
        amount
    )

    await update.message.reply_text(message)


async def bet_history(update, context):
    message = get_bet_history(update.effective_user.id)
    await update.message.reply_text(message)


async def show_odds(update, context):
    from odds import get_all_odds

    lines = ["📖 娱乐模拟赔率\n"]

    for name, odds in get_all_odds().items():
        lines.append(f"{name}：{odds}")

    lines.append("\n仅供娱乐模拟，不涉及现金。")

    await update.message.reply_text("\n".join(lines))


async def statistics(update, context):
    records = get_draw_history(100)

    if not records:
        await update.message.reply_text("暂无统计数据。")
        return

    big = sum(1 for x in records if x["total"] >= 14)
    small = len(records) - big
    odd = sum(1 for x in records if x["total"] % 2 == 1)
    even = len(records) - odd

    await update.message.reply_text(
        f"📈 开奖统计（最近 {len(records)} 期）\n\n"
        f"大：{big}\n"
        f"小：{small}\n"
        f"单：{odd}\n"
        f"双：{even}"
    )


async def admin_center(update, context):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("没有管理员权限。")
        return

    await update.message.reply_text(
        "🛠 管理员中心\n\n"
        "增加虚拟积分：\n"
        "/addpoints 玩家ID 数量\n\n"
        "扣除虚拟积分：\n"
        "/delpoints 玩家ID 数量\n\n"
        "查看玩家：\n"
        "点击「玩家列表」\n\n"
        "查看统计：\n"
        "点击「玩家统计」"
    )


async def add_points_command(update, context):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("没有管理员权限。")
        return

    if len(context.args) != 2:
        await update.message.reply_text(
            "格式：/addpoints 玩家ID 数量"
        )
        return

    try:
        target_id = int(context.args[0])
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text("ID 和积分必须是数字。")
        return

    if amount <= 0:
        await update.message.reply_text("积分数量必须大于零。")
        return

    result = change_points(target_id, amount)

    if result is False:
        await update.message.reply_text("玩家不存在。")
        return

    await update.message.reply_text(
        f"✅ 已增加 {amount} 娱乐虚拟积分。\n"
        f"玩家ID：{target_id}\n"
        f"当前积分：{result}"
    )

    try:
        await context.bot.send_message(
            chat_id=target_id,
            text=f"🎁 管理员为你增加了 {amount} 娱乐虚拟积分。"
        )
    except Exception:
        pass


async def del_points_command(update, context):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("没有管理员权限。")
        return

    if len(context.args) != 2:
        await update.message.reply_text(
            "格式：/delpoints 玩家ID 数量"
        )
        return

    try:
        target_id = int(context.args[0])
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text("ID 和积分必须是数字。")
        return

    if amount <= 0:
        await update.message.reply_text("积分数量必须大于零。")
        return

    result = change_points(target_id, -amount)

    if result is False:
        await update.message.reply_text(
            "玩家不存在或虚拟积分不足。"
        )
        return

    await update.message.reply_text(
        f"✅ 已扣除 {amount} 娱乐虚拟积分。\n"
        f"玩家ID：{target_id}\n"
        f"当前积分：{result}"
    )

    try:
        await context.bot.send_message(
            chat_id=target_id,
            text=f"管理员扣除了你的 {amount} 娱乐虚拟积分。"
        )
    except Exception:
        pass


async def player_list_command(update, context):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("没有管理员权限。")
        return

    await update.message.reply_text(user_list())


async def admin_stats_command(update, context):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("没有管理员权限。")
        return

    await update.message.reply_text(admin_stats())


async def sync_draws(context):
    draws = await asyncio.to_thread(fetch_draws, 10)

    for draw in reversed(draws):
        if not draw["period"]:
            continue

        old = get_draw_history(100)

        if any(str(x["period"]) == draw["period"] for x in old):
            continue

        nums = draw["numbers"]

        save_draw(
            draw["period"],
            nums[0],
            nums[1],
            nums[2],
            draw["time"]
        )

        results = settle_period(draw["period"], nums)

        for result in results:
            if result["won"]:
                message = (
                    f"🎉 本期模拟结算完成！\n"
                    f"期号：{draw['period']}\n"
                    f"中奖返还：{result['payout']} 虚拟积分"
                )
            else:
                message = (
                    f"本期模拟结算完成。\n"
                    f"期号：{draw['period']}\n"
                    f"本次未中奖。"
                )

            try:
                await context.bot.send_message(
                    chat_id=result["user_id"],
                    text=message
                )
            except Exception:
                pass


async def background_sync(app):
    while True:
        try:
            class JobContext:
                bot = app.bot

            await sync_draws(JobContext())
        except Exception:
            logging.exception("自动同步开奖失败")

        await asyncio.sleep(30)


async def post_init(app):
    init_db()
    app.create_task(background_sync(app))


async def handle_text(update, context):
    user_id = update.effective_user.id
    text = update.message.text

    register_user(
        user_id,
        update.effective_user.username,
        update.effective_user.full_name
    )

    if text == "🎲 最新开奖":
        await latest_draw(update, context)

    elif text == "📊 开奖历史":
        await history(update, context)

    elif text == "🔎 期号查询":
        await update.message.reply_text(
            "请输入：/period 期号"
        )

    elif text == "📈 开奖统计":
        await statistics(update, context)

    elif text == "💰 我的积分":
        await my_points(update, context)

    elif text == "🎯 模拟下注":
        await update.message.reply_text(
            "请输入模拟下注命令：\n"
            "/bet 期号 玩法 内容 积分\n\n"
            "例如：/bet 20261221001 大 大 100"
        )

    elif text == "📋 我的记录":
        await bet_history(update, context)

    elif text == "📖 玩法赔率":
        await show_odds(update, context)

    elif text in ("💳 人工充值", "💸 人工提现"):
        await update.message.reply_text(
            "如需咨询，请联系管理员：\n"
            f"{CONTACT}\n\n"
            "本机器人仅提供不可兑换现金的娱乐虚拟积分。"
        )

    elif text == "👨‍💻 联系管理员":
        await update.message.reply_text(
            f"管理员联系方式：\n{CONTACT}"
        )

    elif text == "🛠 管理员中心":
        await admin_center(update, context)

    elif text == "👥 玩家列表":
        await player_list_command(update, context)

    elif text == "📊 玩家统计":
        await admin_stats_command(update, context)

    else:
        await update.message.reply_text(
            "请选择菜单功能，或发送 /start。"
        )


def main():
    if not TOKEN:
        raise RuntimeError(
            "缺少 TELEGRAM_BOT_TOKEN 环境变量。"
        )

    app = (
        Application.builder()
        .token(TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("period", query_period))
    app.add_handler(CommandHandler("bet", bet_command))
    app.add_handler(CommandHandler("addpoints", add_points_command))
    app.add_handler(CommandHandler("delpoints", del_points_command))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_text
        )
    )

    print("机器人启动成功！")

    app.run_polling()


if __name__ == "__main__":
    main()