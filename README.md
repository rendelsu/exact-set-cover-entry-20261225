# exact-set-cover-entry-20261225

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/rendelsu/exact-set-cover-entry-20261225/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/rendelsu/exact-set-cover-entry-20261225/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover for batches of instances (universe up to 40
elements, up to 64 subsets), in pure Python 3.13 standard library.

The program reads the single `/input/<id>.in` file (or
`$MAKEFUN_INPUT_DIR`) and writes one answer per instance to
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`): the fewest subsets that
cover the universe, or `-1` when some element is in no subset.

Method: dominated subsets are dropped, forced subsets (an element held
by only one subset) are taken, a size lower bound and the greedy cover
bracket the optimum, and a decision search proves or finds covers of
increasing size. The search branches on the uncovered element with the
fewest holders, bans candidates already tried at each branch, prunes
with the sum of the largest remaining gains (packed one byte per
subset into a single integer), skips dominated candidates, and memoizes
failed states.
