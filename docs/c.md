# The C library

`libwareki/` in the repository makes the wareki library into a shared library that C, C++, Python, Go, Rust and so on can call: `libwareki.so` (`.dylib` on macOS, `.dll` on Windows) and `wareki.h`. Prebuilt files for Linux, macOS and Windows are attached to each [release](https://github.com/suru-lang/wareki/releases) from 0.2.0.

```c
/* The time `seconds` (since 1970-01-01 0:00 UTC) at `offset` seconds east of UTC, as `format` says
   ("" = 「%EY%Em月%Ed日 %A %-H時%-M分%-S秒 %Z」), counted in `era` if it is not "". Free the result with wareki_free. */
char *wareki_format(int64_t seconds, int64_t offset, const char *format, const char *era);

/* The time of a date read as `wareki -d` reads it (「2026-11-28」, 「明治5年12月3日」, 「旧暦2033年閏11月1日」 …). */
int64_t wareki_parse(const char *date, int64_t offset);
```

```c
char *s = wareki_format(1795824000, 9 * 3600, "%EY %{六曜}", "");  /* 令和8年 大安 */
wareki_free(s);
```

On an error a call returns `NULL` (or 0) and `wareki_last_error()` has the reason. The full manual, with the format codes and how to build and link, is [libwareki/README.md](https://github.com/suru-lang/wareki/blob/main/libwareki/README.md) ([日本語](https://github.com/suru-lang/wareki/blob/main/libwareki/README_jp.md)).
