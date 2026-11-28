[English](README.md) | [日本語](README_jp.md)

# wareki

A `date`-like command, written in the Japanese programming language [Suru](https://github.com/suru-lang/suru), that answers in the Japanese calendar (wareki). It is also a library, `「和暦」`, that other Suru programs can read.

It is being built in stages (plan: [#1](https://github.com/suru-lang/wareki/issues/1)). This version answers, and reads, the era date for every era from 大化 (645) to 令和, including both courts of the Northern and Southern Courts period, the day of the week, the sexagenary cycle (jikkan jūnishi) of the year and of the day, and the old lunisolar calendar (kyūreki) and rokuyō, for dates from 445 to 2200. From Meiji 6 (1873-01-01, when Japan moved to the Gregorian calendar) the month and day are Gregorian; before that they are the old calendar's, as they were written then. Western dates before 1582-10-15 are Julian, as in Japanese history books (`-g` for the proleptic Gregorian).

## Building

With [kumu](https://github.com/suru-lang/suru/blob/main/README.md):

```sh
kumu 作る      # in a clone of this repository: makes 出力/wareki
kumu 試験      # runs the tests
```

## Usage

```sh
wareki                              # 令和8年11月28日 土曜日 19時51分12秒 JST
wareki -a                           # also the Western date, the sexagenary cycle of the year and the day, the old calendar and rokuyō
wareki -k                           # 旧暦2026年10月20日 大安
wareki -d 1989-01-08                # any date (and time: -d "2026-11-28 10:00", or seconds: -d @0)
wareki -d 1600-10-21                # 慶長5年9月15日 土曜日 0時0分0秒 JST
wareki -d 1333-01-01                # 元弘2年12月14日 金曜日 0時0分0秒 JST(北朝 正慶元年)
wareki -d 明治5年12月3日 +%F         # 1873-01-01 (a Japanese date the other way)
wareki -d 旧暦2033年閏11月1日 +%F    # 2033-12-22 (an old-calendar date)
wareki --元号 明治                   # 明治159年11月28日 … (if Meiji had continued)
wareki '+%EY%-m月%-d日 %{干支}'      # a format, like date +FORMAT
```

| Option | Meaning |
|---|---|
| `-d`, `--date`, `--日付` date | That date and time (`2026-11-28`, `2026/11/28`, `"2026-11-28 10:00"`, `@seconds`, `明治5年12月3日`, `"令和8年11月28日 10:00"`, `旧暦2033年閏11月1日`) |
| `-a`, `--all`, `--すべて` | Also print the Western date, the sexagenary cycle of the year and of the day, the old-calendar date and rokuyō |
| `-k`, `--kyureki`, `--旧暦` | Print the old-calendar date and rokuyō |
| `-e`, `--era`, `--元号` name | Count the year in that era, as if it had continued (`--元号 明治`) |
| `-g`, `--gregorian`, `--グレゴリオ` | Read and write Western dates before 1582-10-15 in the proleptic Gregorian calendar instead of the Julian |
| `-l`, `--local`, `--現地` | Use this computer's UTC offset instead of Japan time |
| `-h`, `--help`, `--使い方` | Print the usage |
| `-V`, `--version`, `--版` | Print the version |

The format takes the codes of `date` (`%Y %m %d %H %M %S %y %e %j %F %T %a %A %u %w %s %Z %z %n %t %%`, and `%-d` for no zero padding), glibc's era codes `%EC` (era), `%Ey` (year in the era) and `%EY` (like `令和元年`), `%Em` and `%Ed` (the month, like `閏4` for a leap month, and the day of the Japanese date), `%{北朝}` (the Northern Court's year, like `正慶元年`, when it differs), and `%{元号読み}`, `%{干支}`, `%{干支読み}`, `%{日干支}` and `%{日干支読み}`, and for the old calendar `%{旧暦}` (like `閏11月1日`), `%{旧暦年}`, `%{旧暦月}` (`閏11` for a leap month), `%{旧暦日}` and `%{六曜}` (empty outside the table).

A Japanese date given to `-d` is read in the calendar of its time: from Meiji 6 as Gregorian, before that as the old calendar (`閏` for a leap month). An era may be followed by `元年`, and digits may be full-width. A day before the era began (`令和元年4月30日`) is an error; `--元号` counts past an era's end instead.

A day with no era (654–686, 686–701, and before 645) is written with the old-calendar year, and the first line ends with `(元号なし、旧暦)`.

The exit code is 0 on success and 1 for an unknown option, a date that cannot be read, or a date outside 445 to 2200.

## The era table

`元号表.suru` has every era with its first day and its first day in the old calendar. The days come from [japanera](https://github.com/nagataaaas/Japanera) (MIT, proleptic Gregorian dates), turned into the old calendar with `旧暦表.suru`; they agree with the known old-calendar dates of the changes of era (大化元年6月19日, 延長元年閏4月11日, 慶長元年10月27日 and so on), and `試験/元号表試験.suru` checks that every era's first day gives its old-calendar date. Meiji starts on 慶応4年1月1日, as the edict of the change of era says (japanera has two days earlier).

## The old-calendar table

`旧暦表.suru` is made by `道具/旧暦表を作る.py` from the table of [QDates.jl](https://github.com/antimon2/QDates.jl) (`道具/QTSRC.bin`, MIT, Copyright (c) 2017 Shunsuke GOTOH; its license is `道具/QDates.jl-LICENSE.md`), which is based on Tadayoshi Funaba's qref.c. It has the first day of every month and the leap months from 445 to 2200. The 2033 problem is settled as the National Astronomical Observatory of Japan does (a leap 11th month in 2033).

`道具/旧暦表を確かめる.py` checks every month from 1873 to 2200 against an astronomical computation (new moons and the middle solar terms, by Meeus's formulas) in CI. In the last run, 4,025 months were the same, 10 were within 20 minutes of midnight (where the computation is not precise enough to tell), 22 were next to months with two middle solar terms (where the rules alone do not decide), and none were different.

## License

MIT ([LICENSE](LICENSE)). The old-calendar table is under QDates.jl's MIT license (`道具/QDates.jl-LICENSE.md`).
