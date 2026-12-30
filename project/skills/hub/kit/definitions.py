"""What the hub publishes. One function per group of results; it may read any stamped result file.

Every number depends on every file its function opens, so keep a function to one set of files.
`what` says what was measured, in plain words. It never says what a result means.
"""
from hub import experiment  # noqa: F401  (used by the functions you add below)

# @experiment("E001")
# def accuracy(h):
#     s = h.json("results/e001/summary.json")
#     plain = h.number("AccuracyPlain", 100 * s["plain"], ".1f", "%", what="Claims judged correctly with the plain prompt")
#     hint = h.number("AccuracyHint", 100 * s["hint"], ".1f", "%", what="Claims judged correctly with the hint")
#     h.series("Accuracy", [plain, hint])                                      # values of a chart
#     h.table("AccuracyTable", ["Prompt", "Accuracy"], [["Plain", plain], ["With the hint", hint]])
