#!/usr/bin/env python3
"""股票 / ETF / 可转债佣金计算器（开源小工具，MIT）

算一件事：同一笔定投/交易，有最低 5 元和免五两种情况下实际交多少佣金，
差额就是免五省下的钱。

用法：
    python3 commission.py --amount 1000 --rate 0.5 --trades 52
    python3 commission.py --amount 3000 --rate 0.5 --trades 12 --no-minimum
    python3 commission.py --demo        # 复现 V2EX 定投帖里的三组数

口径（与 laojuelv.com/kh/ 一致）：
- rate：佣金费率，单位万分之（万 0.5 即 0.5，0.5 / 10000 = 0.005%）。
- 每笔佣金 = 金额 x 费率，不免五时不足 5 元按 5 元收；免五时按实际算，不足 5 元也不补。
- 只算佣金本身，不含印花税（卖出时另计）、过户费等规费。
"""

import argparse
import sys

MIN_COMMISSION = 5.0  # 元，不免五时的每笔最低佣金


def commission_per_trade(amount: float, rate_bp: float, waived: bool) -> float:
    """单笔佣金（元）。rate_bp 为万分之费率，如万 0.5 传 0.5。"""
    raw = amount * rate_bp / 10000.0
    if waived:
        return round(raw, 2)
    return round(max(raw, MIN_COMMISSION), 2)


def total(amount: float, rate_bp: float, trades: int, waived: bool) -> float:
    return round(commission_per_trade(amount, rate_bp, waived) * trades, 2)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="佣金计算器：对比免五与不免五的实际佣金")
    p.add_argument("--amount", type=float, help="每笔金额（元）")
    p.add_argument("--rate", type=float, default=0.5, help="佣金费率（万分之），默认 0.5 即万 0.5")
    p.add_argument("--trades", type=int, default=1, help="交易笔数，默认 1")
    p.add_argument("--no-minimum", action="store_true",
                   help="免五：按实际佣金算，不足 5 元不补（默认是不免五，按 5 元保底）")
    p.add_argument("--demo", action="store_true", help="复现 V2EX 定投帖的三组数")
    args = p.parse_args(argv)

    if args.demo:
        cases = [
            ("每月 3000 元 x 12 笔", 3000, 12),
            ("每周 3000 元 x 52 笔", 3000, 52),
            ("每周 1000 元 x 52 笔", 1000, 52),
        ]
        print(f"{'场景':<22} {'不免五':>8} {'免五':>8} {'一年省下':>8}")
        for label, amount, trades in cases:
            a = total(amount, 0.5, trades, waived=False)
            b = total(amount, 0.5, trades, waived=True)
            print(f"{label:<22} {a:>8.2f} {b:>8.2f} {a - b:>8.2f}")
        print("每周 1000 元 x 52 笔 x 10 年：不免五 2600.00 元，免五 26.00 元，相差 2574.00 元。")
        return 0

    if args.amount is None or args.trades < 1:
        p.error("--amount 与 --trades（>=1）必填，或用 --demo 看示例")
    waived = args.no_minimum
    per = commission_per_trade(args.amount, args.rate, waived)
    tot = total(args.amount, args.rate, args.trades, waived)
    other = total(args.amount, args.rate, args.trades, waived=not waived)
    print(f"每笔 {args.amount:.0f} 元，费率万 {args.rate}，共 {args.trades} 笔，"
          f"{'免五' if waived else '不免五'}：单笔 {per:.2f} 元，合计 {tot:.2f} 元。")
    print(f"对照（{'不免五' if waived else '免五'}）：合计 {other:.2f} 元，相差 {abs(tot - other):.2f} 元。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
