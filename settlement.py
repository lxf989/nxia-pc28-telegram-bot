# settlement.py

import sqlite3
from database import connect


def check_win(bet_type, bet_value, numbers):
    total = sum(numbers)

    big = 14 <= total <= 27
    small = 0 <= total <= 13
    odd = total % 2 == 1
    even = total % 2 == 0

    if bet_type == "大":
        return big

    if bet_type == "小":
        return small

    if bet_type == "单":
        return odd

    if bet_type == "双":
        return even

    if bet_type == "大单":
        return big and odd

    if bet_type == "大双":
        return big and even

    if bet_type == "小单":
        return small and odd

    if bet_type == "小双":
        return small and even

    if bet_type == "对子":
        return len(set(numbers)) == 2

    if bet_type == "豹子":
        return len(set(numbers)) == 1

    if bet_type == "顺子":
        return sorted(numbers) in (
            [1, 2, 3],
            [2, 3, 4],
            [3, 4, 5],
            [4, 5, 6],
            [5, 6, 7],
            [6, 7, 8],
            [7, 8, 9],
        )

    if bet_type == "极值":
        return total in (0, 27)

    if bet_type == "合":
        return numbers[0] + numbers[2] == numbers[1]

    if bet_type == "虎":
        return numbers[0] > numbers[2]

    if bet_type == "龙":
        return numbers[0] < numbers[2]

    return False


def settle_period(period, numbers):

    results = []

    with connect() as conn:

        bets = conn.execute("""
            SELECT * FROM bets
            WHERE period=? AND status='pending'
        """, (str(period),)).fetchall()

        for bet in bets:

            won = check_win(
                bet["bet_type"],
                bet["bet_value"],
                numbers
            )

            payout = 0

            if won:
                payout = int(
                    bet["amount"] * bet["odds"]
                )

            conn.execute("""
                UPDATE bets
                SET status=?, payout=?
                WHERE id=? AND status='pending'
            """, (
                "won" if won else "lost",
                payout,
                bet["id"]
            ))

            if payout > 0:
                conn.execute("""
                    UPDATE users
                    SET points=points+?
                    WHERE user_id=?
                """, (payout, bet["user_id"]))

            results.append({
                "user_id": bet["user_id"],
                "bet_type": bet["bet_type"],
                "amount": bet["amount"],
                "won": won,
                "payout": payout
            })

    return results
