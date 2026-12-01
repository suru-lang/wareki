/* Calling libwareki from C / C から libwareki を呼ぶ例
 *
 *   cd libwareki && kumu 作る          (出力/libwareki.so and 出力/wareki.h)
 *   cc 例/main.c -I出力 -L出力 -lwareki -Wl,-rpath,"$PWD/出力" -o 出力/例 && 出力/例
 */
#include <inttypes.h>
#include <stdio.h>
#include <time.h>

#include "wareki.h"

#define JST (9 * 3600)

int main(void) {
    /* A date in the Japanese calendar: seconds, offset, format ("" = default), era ("" = the date's own) */
    char *s = wareki_format(1795824000, JST, "", "");
    printf("%s\n", s); /* 令和8年11月28日 土曜日 9時0分0秒 JST */
    wareki_free(s);    /* the caller frees returned strings / 返った文字列は呼んだ側が解放する */

    s = wareki_format(1795824000, JST, "%{干支}年 旧暦%{旧暦} %{六曜} 日の干支 %{日干支}", "");
    printf("%s\n", s); /* 丙午年 旧暦10月20日 大安 日の干支 丙午 */
    wareki_free(s);

    s = wareki_format((int64_t)time(NULL), JST, "%EY", "明治"); /* the year if Meiji had continued */
    printf("%s\n", s);
    wareki_free(s);

    /* Read a date (Western, Japanese or old-calendar) into seconds */
    int64_t t = wareki_parse("明治5年12月3日", JST);
    s = wareki_format(t, JST, "%F (%EY%Em月%Ed日)", "");
    printf("%s\n", s); /* 1873-01-01 (明治6年1月1日) */
    wareki_free(s);

    /* Holidays and bank business days; dates come back as yyyymmdd / 祝日と銀行の営業日。日付は yyyymmdd で返る */
    s = wareki_holiday_name(2026, 5, 6);
    printf("%s\n", s); /* 振替休日 */
    wareki_free(s);
    printf("%d %d\n", wareki_is_holiday(2026, 11, 23), wareki_is_business_day(2026, 12, 31)); /* 1 0 */
    printf("%" PRId64 " %" PRId64 " %" PRId64 "\n", wareki_next_business_day(2026, 12, 30),
           wareki_modified_following(2026, 10, 31), wareki_add_business_days(2026, 12, 30, 2)); /* 20270104 20261030 20270105 */
    printf("%" PRId64 "\n", wareki_month_end_business_day(2026, 12)); /* 20261230 */

    /* On an error the call returns NULL (or 0) and wareki_last_error() has the reason */
    s = wareki_format(1795824000, JST, "", "知らない元号");
    if (s == NULL) printf("error: %s\n", wareki_last_error());
    t = wareki_parse("令和元年4月30日", JST);
    if (wareki_last_error() != NULL) printf("error: %s\n", wareki_last_error());
    if (wareki_is_business_day(2026, 2, 30) == 0 && wareki_last_error() != NULL) printf("error: %s\n", wareki_last_error());
    return 0;
}
