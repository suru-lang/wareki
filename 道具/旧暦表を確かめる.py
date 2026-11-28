#!/usr/bin/env python3
# 旧暦表.suru の元の表(道具/QTSRC.bin)を、天文計算と比べて確かめます。
#   python3 道具/旧暦表を確かめる.py
#
# 1873年から2200年までの毎月について、次の決まり(天保暦の決まり、今の旧暦の決まり)で月を作り、
# 表の月の始めの日・月の数・閏月と同じかを確かめます。
#   1. 朔(新月)の日(日本時間)を月の1日にする。
#   2. 中気(太陽の黄経が 30 度の倍数)を含む月を、その中気の月にする(冬至 270 度が 11月、雨水 330 度が 1月)。
#   3. 中気を含まない月は、前の月の閏月にする。
#   4. 中気を2つ含む月が出るとき(2033年など)は、冬至・春分・夏至・秋分を 11月・2月・5月・8月 に置く(国立天文台と同じ)。
#      この場合は決まり 2・3 だけでは月の名前が決まらないので、表と比べず「決まりだけでは決まらない」と数えます。
#
# 朔は Meeus「Astronomical Algorithms」49章、太陽の黄経は 25章(章末の簡単な式に章動と光行差を足す)、
# ΔT は Espenak と Meeus の式です。中気や朔が日付の変わり目から CLOSE 分のうちにある月は、
# 計算の誤差で日がずれうるので、違っていても「境目に近い」と数えて失敗にはしません。
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 旧暦表を作る import years  # noqa: E402

EPOCH_JDN = 2440588
JST = 9 / 24
CLOSE = 20  # 分


def delta_t(y):
    """ΔT(秒)。Espenak と Meeus(2006)の式。"""
    if y < 1900:
        t = y - 1860
        return 7.62 + 0.5737 * t - 0.251754 * t**2 + 0.01680668 * t**3 - 0.0004473624 * t**4 + t**5 / 233174
    if y < 1920:
        t = y - 1900
        return -2.79 + 1.494119 * t - 0.0598939 * t**2 + 0.0061966 * t**3 - 0.000197 * t**4
    if y < 1941:
        t = y - 1920
        return 21.20 + 0.84493 * t - 0.076100 * t**2 + 0.0020936 * t**3
    if y < 1961:
        t = y - 1950
        return 29.07 + 0.407 * t - t**2 / 233 + t**3 / 2547
    if y < 1986:
        t = y - 1975
        return 45.45 + 1.067 * t - t**2 / 260 - t**3 / 718
    if y < 2005:
        t = y - 2000
        return 63.86 + 0.3345 * t - 0.060374 * t**2 + 0.0017275 * t**3 + 0.000651814 * t**4 + 0.00002373599 * t**5
    if y < 2050:
        t = y - 2000
        return 62.92 + 0.32217 * t + 0.005589 * t**2
    if y < 2150:
        return -20 + 32 * ((y - 1820) / 100) ** 2 - 0.5628 * (2150 - y)
    u = (y - 1820) / 100
    return -20 + 32 * u * u


def d2r(x):
    return math.radians(x % 360)


def new_moon_jde(k):
    """k 番目の朔の JDE(力学時)。Meeus 49章。"""
    t = k / 1236.85
    jde = 2451550.09766 + 29.530588861 * k + 0.00015437 * t**2 - 0.000000150 * t**3 + 0.00000000073 * t**4
    e = 1 - 0.002516 * t - 0.0000074 * t**2
    m = d2r(2.5534 + 29.10535670 * k - 0.0000014 * t**2 - 0.00000011 * t**3)
    mp = d2r(201.5643 + 385.81693528 * k + 0.0107582 * t**2 + 0.00001238 * t**3 - 0.000000058 * t**4)
    f = d2r(160.7108 + 390.67050284 * k - 0.0016118 * t**2 - 0.00000227 * t**3 + 0.000000011 * t**4)
    om = d2r(124.7746 - 1.56375588 * k + 0.0020672 * t**2 + 0.00000215 * t**3)
    c = (-0.40720 * math.sin(mp) + 0.17241 * e * math.sin(m) + 0.01608 * math.sin(2 * mp)
         + 0.01039 * math.sin(2 * f) + 0.00739 * e * math.sin(mp - m) - 0.00514 * e * math.sin(mp + m)
         + 0.00208 * e * e * math.sin(2 * m) - 0.00111 * math.sin(mp - 2 * f) - 0.00057 * math.sin(mp + 2 * f)
         + 0.00056 * e * math.sin(2 * mp + m) - 0.00042 * math.sin(3 * mp) + 0.00042 * e * math.sin(m + 2 * f)
         + 0.00038 * e * math.sin(m - 2 * f) - 0.00024 * e * math.sin(2 * mp - m) - 0.00017 * math.sin(om)
         - 0.00007 * math.sin(mp + 2 * m) + 0.00004 * math.sin(2 * mp - 2 * f) + 0.00004 * math.sin(3 * m)
         + 0.00003 * math.sin(mp + m - 2 * f) + 0.00003 * math.sin(2 * mp + 2 * f) - 0.00003 * math.sin(mp + m + 2 * f)
         + 0.00003 * math.sin(mp - m + 2 * f) - 0.00002 * math.sin(mp - m - 2 * f) - 0.00002 * math.sin(3 * mp + m)
         + 0.00002 * math.sin(4 * mp))
    a = [299.77 + 0.107408 * k - 0.009173 * t**2, 251.88 + 0.016321 * k, 251.83 + 26.651886 * k,
         349.42 + 36.412478 * k, 84.66 + 18.206239 * k, 141.74 + 53.303771 * k, 207.14 + 2.453732 * k,
         154.84 + 7.306860 * k, 34.52 + 27.261239 * k, 207.19 + 0.121824 * k, 291.34 + 1.844379 * k,
         161.72 + 24.198154 * k, 239.56 + 25.513099 * k, 331.55 + 3.592518 * k]
    w = [0.000325, 0.000165, 0.000164, 0.000126, 0.000110, 0.000062, 0.000060, 0.000056, 0.000047,
         0.000042, 0.000040, 0.000037, 0.000035, 0.000023]
    return jde + c + sum(wi * math.sin(d2r(ai)) for wi, ai in zip(w, a))


def sun_longitude(jde):
    """太陽の視黄経(度)。Meeus 25章の式。"""
    t = (jde - 2451545.0) / 36525
    l0 = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    m = 357.52911 + 35999.05029 * t - 0.0001537 * t * t
    mr = d2r(m)
    c = ((1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(mr)
         + (0.019993 - 0.000101 * t) * math.sin(2 * mr) + 0.000289 * math.sin(3 * mr))
    om = d2r(125.04 - 1934.136 * t)
    return (l0 + c - 0.00569 - 0.00478 * math.sin(om)) % 360


def ut_from_jde(jde):
    y = 2000 + (jde - 2451545.0) / 365.25
    return jde - delta_t(y) / 86400


def jst_day(jd_ut):
    """JD(UT)を、日本時間の日の通日と、その日の変わり目からの近さ(分)にする。"""
    x = jd_ut + 0.5 + JST
    day = math.floor(x)
    frac = x - day
    return day - EPOCH_JDN, min(frac, 1 - frac) * 1440


def solar_term_time(target, guess):
    """太陽の黄経が target 度になる JDE(guess の近く)。"""
    jde = guess
    for _ in range(50):
        diff = (target - sun_longitude(jde) + 180) % 360 - 180
        jde += diff / 360 * 365.2422
        if abs(diff) < 1e-7:
            break
    return jde


def main():
    ys, _ = years()
    # 表の月(始めの通日, 年, 月, 閏)
    table = []
    for y, start, months in ys:
        n, m, i = start, 0, 0
        while i < len(months):
            leap = months[i] == "閏"
            if leap:
                i += 1
            else:
                m += 1
            days = 30 if months[i] == "大" else 29
            table.append((n, y, m, leap))
            n += days
            i += 1
    first = [t for t in table if t[1] >= 1873][0][0]
    last = [t for t in table if t[1] <= 2200][-1][0]

    # 朔の日(日本時間)と近さ
    k0 = math.floor((1872.9 - 2000) * 12.3685)
    moons = []
    k = k0
    while True:
        jd = ut_from_jde(new_moon_jde(k))
        day, near = jst_day(jd)
        if day > last + 60:
            break
        moons.append((day, near))
        k += 1
    # 中気の日(日本時間)と近さ
    terms = []
    for y in range(1872, 2202):
        for j in range(12):
            lon = (270 + 30 * j) % 360
            guess = 2451545.0 + (y - 2000) * 365.2422 + (lon - 280) / 360 * 365.2422 + (365.2422 if lon < 270 else 0) - 10
            jd = ut_from_jde(solar_term_time(lon, guess))
            day, near = jst_day(jd)
            terms.append((day, near, lon))
    terms.sort()

    calc = {}
    for (a, an), (b, _) in zip(moons, moons[1:]):
        inside = [(d, nr, lon) for d, nr, lon in terms if a <= d < b]
        calc[a] = (b, an, inside)

    ok = close = undecided = bad = 0
    tstarts = {t[0]: t for t in table}
    for t in table:
        n, y, m, leap = t
        if not (first <= n <= last):
            continue
        if n not in calc:
            # 表の月の始めが朔の日でない
            near = min((abs(n - d), nr) for d, nr in moons)
            if near[0] == 1 and near[1] < CLOSE:
                close += 1
                print(f"境目に近い(朔): 旧{y}年{'閏' if leap else ''}{m}月 通日 {n}")
            else:
                bad += 1
                print(f"違う(朔): 旧{y}年{'閏' if leap else ''}{m}月 通日 {n}")
            continue
        b, an, inside = calc[n]
        if len(inside) > 1:
            undecided += 1
            print(f"決まりだけでは決まらない(中気が2つ): 旧{y}年{'閏' if leap else ''}{m}月 通日 {n}")
            continue
        if len(inside) == 0:
            want_leap = True
            want_m = None
        else:
            want_leap = False
            want_m = ((inside[0][2] // 30) + 1) % 12 + 1
        if (want_leap and leap) or (not want_leap and not leap and want_m == m):
            ok += 1
            continue
        nearest = min([an] + [nr for _, nr, _ in inside] + [nr for d, nr, _ in terms if abs(d - n) <= 1 or abs(d - b) <= 1])
        if nearest < CLOSE:
            close += 1
            print(f"境目に近い(中気): 旧{y}年{'閏' if leap else ''}{m}月 通日 {n}")
        else:
            # 中気が2つの月の近くは、閏の置き方が決まりだけでは決まらない
            if any(len(calc[s][2]) > 1 for s in calc if abs(s - n) <= 30 * 6):
                undecided += 1
                print(f"決まりだけでは決まらない(中気が2つの月の近く): 旧{y}年{'閏' if leap else ''}{m}月 通日 {n}")
            else:
                bad += 1
                print(f"違う(中気): 旧{y}年{'閏' if leap else ''}{m}月 通日 {n} 表 {m}{' 閏' if leap else ''} 計算 {want_m}{' 閏' if want_leap else ''}")
    print(f"同じ {ok}・境目に近い {close}・決まりだけでは決まらない {undecided}・違う {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
