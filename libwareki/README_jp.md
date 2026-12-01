[English](README.md) | [日本語](README_jp.md)

# libwareki: C から使う wareki

libwareki は、[wareki](https://github.com/suru-lang/wareki) のライブラリを、C(と C++・Python・Go・Rust など C を呼べるもの)から呼べる共有ライブラリにしたものです。`libwareki.so`(macOS は `.dylib`、Windows は `.dll`)とヘッダ `wareki.h` です。`wareki` コマンドと同じ書式で和暦に答えます。大化(645年)から令和までの元号、年と日の十干十二支、445年から2200年の旧暦と六曜です。

## 手に入れ方

### 作ってあるファイル

[リリース](https://github.com/suru-lang/wareki/releases)ごとに、linux-amd64・linux-arm64・macos-arm64・windows-amd64 の `wareki-版-環境.tar.gz`(Windows は `.zip`)があります。中身は:

| ファイル | 何か |
| --- | --- |
| `bin/wareki` | コマンド(Windows は `bin/wareki.exe`) |
| `lib/libwareki.so` | ライブラリ(macOS は `.dylib`。Windows は `bin/libwareki.dll` と import ライブラリ `lib/libwareki.dll.a`) |
| `include/wareki.h` | ヘッダ |
| `example.c` | 下の例 |

Linux のファイルは Ubuntu 22.04 で作っていて、glibc 2.35 以上が要ります。ほかには何も要りません(する も clang も要りません)。

### 自分で作る

[する](https://github.com/suru-lang/suru) 0.13.0 以上で:

```sh
cd libwareki
kumu 作る        # 出力/libwareki.so と 出力/wareki.h を作る
kumu 試験        # libwareki.suru の例を動かす
```

## 使い方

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

Windows(MSYS2 の UCRT64 か MinGW)では `-Llib -lwareki` でリンクし、`libwareki.dll` をプログラムの隣に置きます。[`例/main.c`](例/main.c) に全部の関数の例があります。

## 関数

### wareki_format

```c
char *wareki_format(int64_t seconds, int64_t offset, const char *format, const char *era);
```

時刻 `seconds`(1970年1月1日 0時 UTC からの秒。`time()` と同じ)を和暦の文字にします。

- `offset`: 時差。UTC より東へ何秒か。日本時間は `9 * 3600`(32400)です。
- `format`: `date +書式` と同じような書式(「書式」を見てください)。`""` なら既定の `%EY%Em月%Ed日 %A %-H時%-M分%-S秒 %Z` です。
- `era`: `""` ならその日の元号。`"明治"` のように元号の名前を渡すと、その元号が続いていたらの年で数えます(2026年なら `明治159年`)。
- 新しい UTF-8 の文字列を返します。`wareki_free` で解放します。エラーなら `NULL` を返します(「エラー」を見てください)。

### wareki_parse

```c
int64_t wareki_parse(const char *date, int64_t offset);
```

`wareki -d` と同じように日付を読み、その時刻を 1970年1月1日 0時 UTC からの秒で返します。日付は時差 `offset` の地方時として読みます。

- 西暦: `"2026-11-28"`・`"2026/11/28"`・`"2026-11-28 10:00"`・`"2026-11-28T10:00:30"`・`"@1700000000"`(秒)。1582年10月15日より前はユリウス暦です。
- 和暦: `"明治5年12月3日"`・`"令和元年5月1日"`・`"延長元年閏4月11日"`。時刻も付けられます(`"令和8年11月28日 10:00"`)。全角の数字も読みます。
- 旧暦: `"旧暦2033年閏11月1日"`(か `"旧2033年閏11月1日"`)。
- `"今"` は読みません。今の時刻は `time(NULL)` を `wareki_format` に渡します。
- エラーなら 0 を返し、`wareki_last_error()` に理由が入ります。0 は本当の時刻(1970年1月1日 0時 UTC)でもあるので、`wareki_last_error()` で確かめてください。

### 祝日と営業日

```c
char *wareki_holiday_name(int64_t year, int64_t month, int64_t day);
int wareki_is_holiday(int64_t year, int64_t month, int64_t day);
int wareki_is_bank_holiday(int64_t year, int64_t month, int64_t day);
int wareki_is_business_day(int64_t year, int64_t month, int64_t day);
int64_t wareki_next_business_day(int64_t year, int64_t month, int64_t day);
int64_t wareki_previous_business_day(int64_t year, int64_t month, int64_t day);
int64_t wareki_following(int64_t year, int64_t month, int64_t day);
int64_t wareki_preceding(int64_t year, int64_t month, int64_t day);
int64_t wareki_modified_following(int64_t year, int64_t month, int64_t day);
int64_t wareki_add_business_days(int64_t year, int64_t month, int64_t day, int64_t k);
int64_t wareki_month_end_business_day(int64_t year, int64_t month);
```

「wareki/祝日」の日本の祝日と銀行の営業日を、西暦の日付で調べます(`%{祝日}`・`%{営業日}` と同じ決まり)。

- `wareki_holiday_name`: 祝日の名前(`"元日"`・`"振替休日"`・`"国民の休日"` …)。祝日でなければ `""` です。`wareki_free` で解放します。
- `wareki_is_holiday`・`wareki_is_bank_holiday`(土曜・日曜・祝日・12月31日・1月2日・1月3日)・`wareki_is_business_day` は 1 か 0 を返します。
- ほかの関数は日付を yyyymmdd の数(`20270104`)で返します。翌営業日・前営業日、「翌営業日」「前営業日」「修正翌営業日」の決まりで動かした日、`k` 営業日後(`k` が負なら前)の日、その月の最後の営業日です。
- ない日(`2026, 2, 30`)はエラーです。0(か `NULL`)を返し、`wareki_last_error()` に理由が入ります。

### エラー

失敗した呼び出しは `NULL`(か 0)を返し、プログラムは止まりません。そのとき `wareki_last_error()` が理由を返します。UTF-8 の文字列で、同じスレッドで次に呼ぶまで使えます(うまくいった呼び出しの後は `NULL`)。理由の頭には する のソースの位置が付きます(例: `18行目 22文字目: 元号『知らない元号』を知りません`)。失敗するのは:

- 旧暦の表(445年から2200年)の外の日
- 知らない元号の名前、または渡した元号が始まる前の日
- 読めない日付(`日付『…』が読めません`)や、ない日

### wareki.h のほかの関数

`wareki.h` には、する の共有ライブラリにいつもある補助の関数もあります。`wareki_init`(呼ばなくてもよく、最初の呼び出しで初期化します)・`wareki_free`・`wareki_last_error`と、この2つの関数では使わない手札 `wareki_value` の関数です。どのスレッドから呼んでもかまいません。

## 書式

| 書式 | 例(2026年11月28日 9時 JST) |
| --- | --- |
| `%EY` | 令和8年 |
| `%EC` `%Ey` | 令和 / 08 |
| `%Em` `%Ed` | 11 / 28(明治6年より前は旧暦の月と日) |
| `%{北朝}` | 1331年から1392年の北朝の元号。ほかは空 |
| `%{元号読み}` | れいわ |
| `%{干支}` `%{干支読み}` | 丙午 / ひのえうま(年) |
| `%{日干支}` `%{日干支読み}` | 丙午 / ひのえうま(日) |
| `%{旧暦}` | 10月20日(閏月なら `閏11月1日`) |
| `%{旧暦年}` `%{旧暦月}` `%{旧暦日}` | 2026 / 10 / 20 |
| `%{六曜}` | 大安 |
| `%Y %m %d %H %M %S %a %A %F %T %Z %z %s %j …` | `date` と同じ。`%-d` などで 0 を詰めない |

## ライセンス

wareki と同じ MIT です([LICENSE](../LICENSE))。旧暦の表は QDates.jl の MIT ライセンスです([QDates.jl-LICENSE.md](../道具/QDates.jl-LICENSE.md))。
