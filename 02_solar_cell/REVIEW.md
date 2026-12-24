# A second look at the solar cell

The first version was finished and its numbers agreed with theory. Before publishing it, everything was reread from the raw files up: decks, logs and structure files, not just the report. Five things did not hold. They are listed here with what changed, because a result is only worth sharing if it survives being checked.

The original version is still in the commit history, and each fix below is a separate commit.

## 1. One deck had been overwritten for every sweep

**Found:** `sweep.in` was edited by hand for each run, so the saved copy could only reproduce the last case, a 1.0 µm emitter.

**Fixed:** a script now writes one deck per run. For that last case, the generated deck matches the archived one.
