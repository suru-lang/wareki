[English](README.md) | [日本語](README_jp.md)

# wareki

A `date`-like command, written in the Japanese programming language [Suru](https://github.com/suru-lang/suru), that answers in the Japanese calendar (wareki). It is also a library, `「和暦」`, that other Suru programs can read.

It is being built in stages (plan: [#1](https://github.com/suru-lang/wareki/issues/1)). This version answers, and reads, the era date for every era from 大化 (645) to 令和, including both courts of the Northern and Southern Courts period, the day of the week, the sexagenary cycle (jikkan jūnishi) of the year and of the day, and the old lunisolar calendar (kyūreki) and rokuyō, for dates from 445 to 2200. From Meiji 6 (1873-01-01, when Japan moved to the Gregorian calendar) the month and day are Gregorian; before that they are the old calendar's, as they were written then. Western dates before 1582-10-15 are Julian, as in Japanese history books (`-g` for the proleptic Gregorian).

## Installing and building

With [kumu](https://github.com/suru-lang/suru/blob/main/README.md):

```sh
kumu 導入 github.com/suru-lang/wareki   # build the newest version and put wareki in ~/.local/bin
kumu 作る                               # in a clone of this repository: makes 出力/wareki
kumu 導入                               # in a clone: put that build in ~/.local/bin
kumu 試験                               # runs the tests
```

`kumu 導入` says how to add `~/.local/bin` to PATH if it is missing, and `--先 フォルダ` puts wareki somewhere else. It needs Suru 0.13.0 or later (`組.suru` names the files of the API documentation with `文書`).

### As a library

Other Suru programs can read the library `「和暦」` (the eras, the sexagenary cycle, the old calendar and the formatter; see "API documentation"). Add this repository to `依存` in your `組.suru`:

```suru
依存 とは 「github.com/suru-lang/wareki」
```

```suru
「wareki/和暦」 を 読み込んで 使う

# 2026-11-28 is 令和8年11月28日, a 大安 day of 丙午
今日 とは 2026 と 11 と 28 を 西暦通日にする

例えば （（今日 を 和暦日付にして 取出する） を 和暦文字列にする） は 「令和8年11月28日」 です
例えば （（今日 を 旧暦にして 取出する） を 六曜にする） は 「大安」 です
例えば （（今日 を 日干支番号にする） を 干支にする） は 「丙午」 です
```

### Prebuilt files

From version 0.2.0, each [release](https://github.com/suru-lang/wareki/releases) has `wareki-VERSION-PLATFORM.tar.gz` (`.zip` for Windows) for linux-amd64, linux-arm64, macos-arm64 and windows-amd64, made by the workflow `.github/workflows/配布.yml` when a release is published. Each has the command (`bin/wareki`) and the C library (`lib/`, `include/wareki.h`), and needs nothing else to run (no Suru, no clang).

### From C

[`libwareki/`](libwareki/README.md) makes the library into a shared library that C, C++, Python, Go, Rust and so on can call (`libwareki.so`, `.dylib`, `.dll` and `wareki.h`). The two main functions are:

```c
char *wareki_format(int64_t seconds, int64_t offset, const char *format, const char *era);
int64_t wareki_parse(const char *date, int64_t offset);
```

`wareki_format(1795824000, 9 * 3600, "", "")` is 「令和8年11月28日 土曜日 9時0分0秒 JST」. Holidays and bank business days can be looked up too (`wareki_holiday_name`, `wareki_is_business_day`, `wareki_following` and others, with dates as yyyymmdd). The manual is [libwareki/README.md](libwareki/README.md).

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
| `-a`, `--all`, `--すべて` | Also print the Western date, the sexagenary cycle of the year and of the day, the old-calendar date and rokuyō (and the holiday, on a holiday) |
| `-k`, `--kyureki`, `--旧暦` | Print the old-calendar date and rokuyō |
| `-e`, `--era`, `--元号` name | Count the year in that era, as if it had continued (`--元号 明治`) |
| `-g`, `--gregorian`, `--グレゴリオ` | Read and write Western dates before 1582-10-15 in the proleptic Gregorian calendar instead of the Julian |
| `-l`, `--local`, `--現地` | Use this computer's UTC offset instead of Japan time |
| `-h`, `--help`, `--使い方` | Print the usage |
| `-V`, `--version`, `--版` | Print the version |

The format takes the codes of `date` (`%Y %m %d %H %M %S %y %e %j %F %T %a %A %u %w %s %Z %z %n %t %%`, and `%-d` for no zero padding), glibc's era codes `%EC` (era), `%Ey` (year in the era) and `%EY` (like `令和元年`), `%Em` and `%Ed` (the month, like `閏4` for a leap month, and the day of the Japanese date), `%{北朝}` (the Northern Court's year, like `正慶元年`, when it differs), and `%{元号読み}`, `%{干支}`, `%{干支読み}`, `%{日干支}` and `%{日干支読み}`, and for the old calendar `%{旧暦}` (like `閏11月1日`), `%{旧暦年}`, `%{旧暦月}` (`閏11` for a leap month), `%{旧暦日}` and `%{六曜}` (empty outside the table), and `%{祝日}` (the holiday's name) and `%{営業日}` (`営業日` or `休業日`; see "Holidays and business days").

A Japanese date given to `-d` is read in the calendar of its time: from Meiji 6 as Gregorian, before that as the old calendar (`閏` for a leap month). An era may be followed by `元年`, and digits may be full-width. A day before the era began (`令和元年4月30日`) is an error; `--元号` counts past an era's end instead.

A day with no era (654–686, 686–701, and before 645) is written with the old-calendar year, and the first line ends with `(元号なし、旧暦)`.

The exit code is 0 on success and 1 for an unknown option, a date that cannot be read, or a date outside 445 to 2200.

## Holidays and business days

`「wareki/祝日」` (`祝日.suru`) tells the Japanese public holidays and the business days of banks, for things like transfer and payment dates. Days are day numbers (`通日`) as in `「wareki/和暦」`.

```suru
「wareki/和暦」 を 読み込んで 使う
「wareki/祝日」 を 読み込んで 使う

例えば （（2026 と 5 と 6） を 西暦通日にして 祝日名にする） は 「振替休日」 です
例えば （（2026 と 9 と 22） を 西暦通日にして 祝日名にする） は 「国民の休日」 です
例えば （（2026 と 12 と 31） を 西暦通日にして 翌営業日調整する） は （2027 と 1 と 4） を 西暦通日にする です
例えば （2026 と 12 を 月末営業日にする） は （2026 と 12 と 30） を 西暦通日にする です
```

| Name | Meaning |
|---|---|
| `n を 祝日名にする` / `n が 祝日である` | The holiday's name (`「元日」`, `「振替休日」`, `「国民の休日」`, …), or `「」` / whether it is a holiday |
| `y を 祝日一覧にする` | The holidays of the year, as `祝日` records (`通日` and `名前`) |
| `n が 銀行休業日である` / `n が 営業日である` | Saturdays, Sundays, holidays, 31 December, 2 and 3 January are bank holidays (Banking Act) / the other days |
| `n を 翌営業日にする` / `n を 前営業日にする` | The first business day after / the last one before day n |
| `n を 翌営業日調整する` / `前営業日調整する` / `修正翌営業日調整する` | Day n if it is a business day, else the next / previous one / the next one unless that is in the next month (following, preceding, modified following) |
| `n を k で 営業日加算する` | k business days after day n (before it for a negative k) |
| `a から b を 営業日数にする` | The number of business days after a up to b |
| `y と m を 月初営業日にする` / `月末営業日にする` | The first / last business day of the month |

1. **The law as it stood each year.** The holidays follow the Act on National Holidays from 20 July 1948, with each change (成人の日 on the second Monday from 2000, 海の日 from 1996, 山の日 from 2016, 天皇誕生日 moving, the Olympic dates of 2020 and 2021, …), the one-off holidays for imperial ceremonies, the substitute holiday (振替休日) from 12 April 1973 (from 2007, the first day after a Sunday holiday that is not a holiday) and the citizens' holiday (国民の休日) from 27 December 1985. The 1,329 holidays from 1970 to 2050 match the list of [holiday_jp](https://github.com/holiday-jp/holiday_jp).
2. **The equinox days are computed.** The vernal and autumnal equinox days come from the usual formula (good from 1900 to 2150). The government announces them each February for the next year only, so the later ones are a forecast.
3. **In the command too.** `-a` prints a `祝日:` line on a holiday, and the format takes `%{祝日}` (the name, empty if none) and `%{営業日}` (`営業日` or `休業日`): `wareki -d 2026-05-06 '+%F %{祝日} %{営業日}'` prints `2026-05-06 振替休日 休業日`.

## The era table

`元号表.suru` has every era with its first day and its first day in the old calendar. The days come from [japanera](https://github.com/nagataaaas/Japanera) (MIT, proleptic Gregorian dates), turned into the old calendar with `旧暦表.suru`; they agree with the known old-calendar dates of the changes of era (大化元年6月19日, 延長元年閏4月11日, 慶長元年10月27日 and so on), and `試験/元号表試験.suru` checks that every era's first day gives its old-calendar date. Meiji starts on 慶応4年1月1日, as the edict of the change of era says (japanera has two days earlier).

## The old-calendar table

`旧暦表.suru` is made by `道具/旧暦表を作る.py` from the table of [QDates.jl](https://github.com/antimon2/QDates.jl) (`道具/QTSRC.bin`, MIT, Copyright (c) 2017 Shunsuke GOTOH; its license is `道具/QDates.jl-LICENSE.md`), which is based on Tadayoshi Funaba's qref.c. It has the first day of every month and the leap months from 445 to 2200. The 2033 problem is settled as the National Astronomical Observatory of Japan does (a leap 11th month in 2033).

`道具/旧暦表を確かめる.py` checks every month from 1873 to 2200 against an astronomical computation (new moons and the middle solar terms, by Meeus's formulas) in CI. In the last run, 4,025 months were the same, 10 were within 20 minutes of midnight (where the computation is not precise enough to tell), 22 were next to months with two middle solar terms (where the rules alone do not decide), and none were different.

## API documentation

The API documentation of the library is made from the comments in `和暦.suru`, `元号表.suru` and `祝日.suru` (the files named by `文書` in `組.suru`): the head comment of each file and the comment right above each public definition, written in English. It is published at https://wareki.readthedocs.io/en/latest/.

```sh
kumu 文書                                                            # writes docs/api/和暦.md, 元号表.md and 祝日.md
pip install -r docs/requirements.txt && sphinx-build docs docs/_build   # HTML in docs/_build
```

`docs/` and `.readthedocs.yaml` were written by `kumu 文書 --雛形`. On every build, Read the Docs downloads kumu 0.13.0, runs `kumu 文書 --出力 docs/api` and then Sphinx, so the generated pages are not committed. The editor hover shows the same descriptions.

## License

MIT ([LICENSE](LICENSE)). The old-calendar table is under QDates.jl's MIT license (`道具/QDates.jl-LICENSE.md`).
