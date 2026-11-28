#!/usr/bin/env python3
# 道具/QTSRC.bin(QDates.jl の旧暦の表)から 旧暦表.suru を作ります。
#   python3 道具/旧暦表を作る.py > 旧暦表.suru
#
# QTSRC.bin は1か月1バイトで、445年1月1日(旧暦)から順に並んでいます。
#   下の1ビット: 閏月なら1
#   その上の1ビット: 年の初めの月なら1
#   その上の6ビット: その月の日数(29 か 30)
# 出どころ: https://github.com/antimon2/QDates.jl (src/qref/QTSRC.bin、commit aabafed、MIT)。
# QDates.jl の表は、船場(Tadayoshi Funaba)さんの qref.c を元にしています。
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST_JDN = 1883618   # 旧445年1月1日のユリウス通日
EPOCH_JDN = 2440588   # 1970年1月1日のユリウス通日(通日 0)
FIRST_YEAR = 445


def years():
    data = open(os.path.join(HERE, "QTSRC.bin"), "rb").read()
    jdn = FIRST_JDN
    out = []  # (年, 始めの通日, 月の字)
    year = FIRST_YEAR - 1
    for b in data:
        leap = b & 1
        new_year = (b >> 1) & 1
        days = b >> 2
        if days not in (29, 30):
            raise SystemExit(f"月の日数が {days} です")
        if new_year:
            year += 1
            out.append([year, jdn - EPOCH_JDN, ""])
        out[-1][2] += ("閏" if leap else "") + ("大" if days == 30 else "小")
        jdn += days
    return out, jdn - EPOCH_JDN


def main():
    ys, end = years()
    w = sys.stdout.write
    w("# SPDX-License-Identifier: MIT\n")
    w("# このファイルは 道具/旧暦表を作る.py が作りました。手で書きかえないでください。\n")
    w("# 旧暦(太陰太陽暦)の、445年から2200年までの毎年の表です。\n")
    w("# 元は QDates.jl(https://github.com/antimon2/QDates.jl、MIT、Copyright (c) 2017 Shunsuke GOTOH)の表で、\n")
    w("# それは船場(Tadayoshi Funaba)さんの qref.c を元にしています。ライセンスの全文は 道具/QDates.jl-LICENSE.md です。\n")
    w("#\n")
    w("# `y を 旧年表にする` は、旧暦の y 年の 旧年表(始め: 1月1日の通日、月々: 月ごとに 「大」(30日)か 「小」(29日)、閏月は前に 「閏」)。\n\n")
    w("# 旧暦の1年: 始め(1月1日の通日。1970年1月1日が 0)と、月ごとの大小。\n")
    w("旧年表 とは 始め は 数 で 月々 は 文字列 の 組\n\n")
    w(f"# 表の最初の年と最後の年。\n表の最初の年 とは {ys[0][0]}\n表の最後の年 とは {ys[-1][0]}\n\n")
    w(f"# 表の最後の日の次の日の通日。\n表の終わり とは {end}\n\n")
    w("数 を 旧年表にする は 旧年表\n")
    for i, (y, start, months) in enumerate(ys):
        head = "y" if i == len(ys) - 1 else str(y)
        w(f"{head} を 旧年表にする とは 始め は {start} で 月々 は 「{months}」 の 旧年表\n")


if __name__ == "__main__":
    main()
