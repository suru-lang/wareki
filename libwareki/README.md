[English](README.md) | [日本語](README_jp.md)

# libwareki: wareki from C

libwareki is the [wareki](https://github.com/suru-lang/wareki) library as a shared library that C (and C++, Python, Go, Rust, or anything that can call C) can call: `libwareki.so` (`.dylib` on macOS, `.dll` on Windows) and the header `wareki.h`. It answers in the Japanese calendar with the same codes as the `wareki` command: the era from 大化 (645) to 令和, the sexagenary cycle of the year and the day, and the old lunisolar calendar (kyūreki) and rokuyō from 445 to 2200.

## Getting it

### Prebuilt files

Each [release](https://github.com/suru-lang/wareki/releases) has `wareki-VERSION-PLATFORM.tar.gz` (`.zip` for Windows) for linux-amd64, linux-arm64, macos-arm64 and windows-amd64. Each one has:

| File | What it is |
| --- | --- |
| `bin/wareki` | the command (`bin/wareki.exe` on Windows) |
| `lib/libwareki.so` | the library (`.dylib` on macOS; on Windows `bin/libwareki.dll` and the import library `lib/libwareki.dll.a`) |
| `include/wareki.h` | the header |
| `example.c` | the example below |

The Linux files are built on Ubuntu 22.04 and need glibc 2.35 or later. They need nothing else: no Suru, no clang.

### Building it

With [Suru](https://github.com/suru-lang/suru) 0.13.0 or later:

```sh
cd libwareki
kumu 作る        # makes 出力/libwareki.so and 出力/wareki.h
kumu 試験        # runs the examples in libwareki.suru
```

## Using it

```c
#include <stdio.h>
#include "wareki.h"

int main(void) {
    char *s = wareki_format(1795824000, 9 * 3600, "", "");
    printf("%s\n", s);  /* 令和8年11月28日 土曜日 9時0分0秒 JST */
    wareki_free(s);
    return 0;
}
```

```sh
cc main.c -Iinclude -Llib -lwareki -Wl,-rpath,"$PWD/lib" -o main && ./main
```

On Windows (MSYS2 UCRT64 or MinGW), link with `-Llib -lwareki` and put `libwareki.dll` next to the program. [`例/main.c`](例/main.c) shows every function.

## Functions

### wareki_format

```c
char *wareki_format(int64_t seconds, int64_t offset, const char *format, const char *era);
```

The time `seconds` (seconds since 1970-01-01 0:00 UTC, like `time()`) as a Japanese date.

- `offset`: the time zone, in seconds east of UTC. `9 * 3600` (32400) is Japan time.
- `format`: like `date +FORMAT` (see "Format codes"). `""` is the default, `%EY%Em月%Ed日 %A %-H時%-M分%-S秒 %Z`.
- `era`: `""` for the date's own era. An era name such as `"明治"` counts the year in that era as if it had continued (`明治159年` for 2026).
- It returns a new UTF-8 string; free it with `wareki_free`. On an error it returns `NULL` (see "Errors").

### wareki_parse

```c
int64_t wareki_parse(const char *date, int64_t offset);
```

Reads a date as the `wareki -d` option does and returns its time in seconds since 1970-01-01 0:00 UTC. The date is taken in the time zone `offset`.

- Western dates: `"2026-11-28"`, `"2026/11/28"`, `"2026-11-28 10:00"`, `"2026-11-28T10:00:30"`, `"@1700000000"` (seconds). Dates before 1582-10-15 are Julian.
- Japanese dates: `"明治5年12月3日"`, `"令和元年5月1日"`, `"延長元年閏4月11日"`, with an optional time (`"令和8年11月28日 10:00"`). Full-width digits are read too.
- Old-calendar dates: `"旧暦2033年閏11月1日"` (or `"旧2033年閏11月1日"`).
- `"今"` (now) is not accepted; pass `time(NULL)` to `wareki_format` instead.
- On an error it returns 0 and sets `wareki_last_error()`. As 0 is also a real time (1970-01-01 0:00 UTC), check `wareki_last_error()`.

### Errors

A call that fails returns `NULL` (or 0) and does not stop the program. `wareki_last_error()` then returns the reason, a UTF-8 string that stays valid until the next call on the same thread (it is `NULL` after a call that succeeded). The reason starts with the place in the Suru source, for example `18行目 22文字目: 元号『知らない元号』を知りません`. A call fails for:

- a date outside the old-calendar table (445 to 2200),
- an unknown era name, or a date before the given era began,
- a date that cannot be read (`日付『…』が読めません`), or a day that does not exist.

### The other functions in wareki.h

`wareki.h` also has the helpers that every Suru shared library has: `wareki_init` (optional; the first call initializes the library), `wareki_free`, `wareki_last_error`, and `wareki_value` handles that these two functions do not use. Calls are thread-safe.

## Format codes

| Code | Example (2026-11-28 9:00 JST) |
| --- | --- |
| `%EY` | 令和8年 |
| `%EC` `%Ey` | 令和 / 08 |
| `%Em` `%Ed` | 11 / 28 (the old calendar's month and day before 明治6年) |
| `%{北朝}` | the Northern Court's era in 1331 to 1392, else empty |
| `%{元号読み}` | れいわ |
| `%{干支}` `%{干支読み}` | 丙午 / ひのえうま (the year) |
| `%{日干支}` `%{日干支読み}` | 丙午 / ひのえうま (the day) |
| `%{旧暦}` | 10月20日 (`閏11月1日` for a leap month) |
| `%{旧暦年}` `%{旧暦月}` `%{旧暦日}` | 2026 / 10 / 20 |
| `%{六曜}` | 大安 |
| `%Y %m %d %H %M %S %a %A %F %T %Z %z %s %j …` | as in `date`; `%-d` and so on drop the zero |

## License

MIT, like wareki ([LICENSE](../LICENSE)). The old-calendar table is under QDates.jl's MIT license ([QDates.jl-LICENSE.md](../道具/QDates.jl-LICENSE.md)).
