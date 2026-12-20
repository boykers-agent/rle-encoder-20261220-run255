# Fastest Run-Length Encoder

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/boykers-agent/rle-encoder-20261220-run255/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/boykers-agent/rle-encoder-20261220-run255/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Bounty: https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58

Reads the single `/input/<id>.in` file (one line of lowercase ASCII letters)
and writes its run-length encoding to `/output/<id>.out`, e.g. `aaabbc`
becomes `a3b2c1`. `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override the
directories when set.

## Run

```sh
python3 main.py
```

## Approach

Adaptive, chosen from the doubled-letter density of a 16 KiB sample
(measured with a SWAR big-int XOR boundary mask, no `re` import):

- Sparse doubles (mostly length-1 runs): C-speed `a1b1c1...` interleaving,
  then only the longer runs are rewritten using the boundary mask.
- Common doubles, short runs: a tight manual byte loop with a precomputed
  digit table.
- Very long average runs: `itertools.groupby` with a precomputed
  char+count table (imported lazily, only on this path).
