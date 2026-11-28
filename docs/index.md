# wareki

A `date`-like command, written in [Suru](https://github.com/suru-lang/suru), that answers in the Japanese calendar (wareki), and the library `「和暦」` that it is built on. The library has the eras from 大化 (645) to 令和, the sexagenary cycle of the year and the day, the old lunisolar calendar (kyūreki) and rokuyō from 445 to 2200, and a `date`-style formatter.

```sh
wareki                 # 令和8年11月28日 土曜日 10時0分0秒 JST
wareki -a -d 1873-01-01
wareki --元号 明治      # the year if Meiji had continued
```

The usage of the command is in the [README](https://github.com/suru-lang/wareki/blob/main/README.md).

```{toctree}
:maxdepth: 1
:caption: C

c
```

```{toctree}
:maxdepth: 2
:caption: API
:glob:

api/**
```
