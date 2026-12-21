# admin.py

import os
from database import change_points, get_user, get_all_users, get_user_count

ADMIN_IDS = {
    int(x.strip())
    for x in os.getenv("ADMIN_IDS", "8957110767").split(",")
    if x.strip().isdigit()
}


def is_admin(user_id):
    return int(user_id) in ADMIN_IDS


def add_points(user_id, amount):
    if not is_admin(user_id):
        return False, "没有管理员权限。"

    if not isinstance(amount, int) or amount <= 0:
        return False, "积分数量必须是正整数。"

    result = change_points(user_id, amount)

    if result is False:
        return False, "用户不存在。"

    return True, f"操作成功，当前虚拟积分：{result}"


def remove_points(user_id, amount):
    if not is_admin(user_id):
        return False, "没有管理员权限。"

    if not isinstance(amount, int) or amount <= 0:
        return False, "积分数量必须是正整数。"

    result = change_points(user_id, -amount)

    if result is False:
        return False, "用户不存在或积分不足。"

    return True, f"操作成功，当前虚拟积分：{result}"


def user_list():
    users = get_all_users()

    if not users:
        return "暂无玩家。"

    lines = ["👥 玩家列表"]

    for user in users[:50]:
        lines.append(
            f"\nID：{user['user_id']}\n"
            f"用户名：@{user['username'] or '未设置'}\n"
            f"虚拟积分：{user['points']}"
        )

    return "\n".join(lines)


def admin_stats():
    return f"当前注册玩家：{get_user_count()} 人"
