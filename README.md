# ayatsuri

Library written in [Cyrius](https://github.com/MacCracken/cyrius).
Re-exported as `dist/ayatsuri.cyr` via `cyrius distlib`.

## Build

```sh
cyrius deps                                              # resolve stdlib deps
cyrius build programs/smoke.cyr build/ayatsuri-smoke         # compile-link smoke
cyrius distlib                                           # produce dist/ayatsuri.cyr
cyrius test                                              # run tests/*.tcyr
```

## License

GPL-3.0-only
