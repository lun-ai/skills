"""Example figure. Copy it to fig_<name>.py and change the names to ones your hub has.

`paper.py build` runs every figures/fig_*.py from the paper folder. Values come from the hub by name.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reader import Ledger

led = Ledger("generated/numbers.json")

fig, ax = plt.subplots(figsize=(3.3, 2.2))
ax.bar(["Plain", "With the hint"], led.series("Accuracy"))
ax.set_ylabel("Claims judged correctly (%)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/out/fig_example.pdf", metadata={"CreationDate": None})
