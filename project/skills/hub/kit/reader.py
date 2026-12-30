"""Read the results hub. The blog build, the paper build and custom figures all use this file.

    from reader import Ledger
    led = Ledger("hub/build/numbers.json")
    led.shown("SteerOutcomeTwo")        # 14.9, the number as printed
    led.display("SteerOutcomeTwo")      # "+14.9"
    led.series("SteerOutcome")          # [14.9, 27.3]
    led.data("SteerScatter")            # path of a data file, for a figure with many points
    led.holds("SteerOutcomeThree > SteerOutcomeTwo")

Standard library only. It never writes.
"""
from __future__ import annotations

import ast
import json
import operator
import re
from pathlib import Path

NAME = r"[A-Z][A-Za-z0-9]*"
OPS = {ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Lt: operator.lt, ast.LtE: operator.le,
       ast.Eq: operator.eq, ast.NotEq: operator.ne}
ARITH = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


class HubError(Exception):
    pass


class Ledger:
    def __init__(self, source):
        self.folder = None if isinstance(source, dict) else Path(source).resolve().parent
        data = source if isinstance(source, dict) else json.loads(Path(source).read_text(encoding="utf-8"))
        self.numbers, self.tables, self._series, self._data = data["numbers"], data["tables"], data["series"], data["data"]
        self.used = set()  # every name asked for, so a build can list what a page shows

    def number(self, name: str) -> dict:
        if name not in self.numbers:
            raise HubError(f"no number named {name} in the hub")
        self.used.add(name)
        return self.numbers[name]

    def data(self, name: str) -> Path:
        """The file behind a dense figure, published with h.data."""
        if name not in self._data:
            raise HubError(f"no data named {name} in the hub")
        self.used.add(name)
        return self.folder / self._data[name]["file"]

    def display(self, name: str) -> str:
        return self._data[name]["display"] if name in self._data else self.number(name)["display"]

    def shown(self, name: str) -> float:
        return self.number(name)["shown"]

    def series_names(self, name: str) -> list[str]:
        if name not in self._series:
            raise HubError(f"no series named {name} in the hub")
        return self._series[name]["numbers"]

    def series(self, name: str) -> list[float]:
        return [self.shown(n) for n in self.series_names(name)]

    def not_ready(self, names) -> list[str]:
        """Why each number may not go into a final version. Empty when all are ready."""
        out = []
        for n in sorted(set(names)):
            d = self._data.get(n) or self.number(n)
            why = [] if d["ready"] else [w for w in (
                d["status"] if d["status"] != "current" else "", d["review"] if d["review"] != "approved" else "") if w]
            if why:
                out.append(f"{n} ({d['display']}): {', '.join(why)}")
        return out

    def holds(self, claim: str) -> bool:
        """Whether a comparison is true of the numbers as printed, e.g. `A > B`, `A - B >= 5`, `Low > 0`."""
        try:
            node = ast.parse(claim.strip(), mode="eval").body
        except SyntaxError:
            raise HubError(f"cannot read the check `{claim.strip()}`") from None
        if not isinstance(node, ast.Compare):
            raise HubError(f"the check `{claim.strip()}` compares nothing")
        terms = [self._value(t, claim) for t in [node.left, *node.comparators]]
        for op, a, b in zip(node.ops, terms, terms[1:]):
            if type(op) not in OPS:
                raise HubError(f"cannot read the check `{claim.strip()}`")
            if not OPS[type(op)](round(a, 9), round(b, 9)):
                return False
        return True

    def _value(self, node, claim):
        if isinstance(node, ast.Name):
            return self.shown(node.id)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -self._value(node.operand, claim)
        if isinstance(node, ast.BinOp) and type(node.op) in ARITH:
            try:
                return ARITH[type(node.op)](self._value(node.left, claim), self._value(node.right, claim))
            except ZeroDivisionError:
                raise HubError(f"the check `{claim.strip()}` divides by zero") from None
        raise HubError(f"cannot read the check `{claim.strip()}`")

    def failed_checks(self, claims) -> list[str]:
        """One line per claim that is false or unreadable."""
        out = []
        for c in claims:
            try:
                if not self.holds(c):
                    names = re.findall(NAME, c)
                    out.append(f"`{c.strip()}` is false ({', '.join(f'{n} = {self.display(n)}' for n in names)})")
            except HubError as e:
                out.append(str(e))
        return out
