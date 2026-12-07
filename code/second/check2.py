# ESTIMATE (guess, nothing was run): facet row: largest matrix 48x50, under 2 s, under 40 MB; B row: largest matrix 48x31, under 2 s, under 40 MB; 385 row: largest matrix 240x53 (exact Fractions, two eliminations of at most about 52*240*53 = 0.7 million operations each, 1 to 3 microseconds per operation), 3 to 10 s, under 80 MB; largest search in every row: 1 candidate (one parameter t in an interval computed exactly), multisets of lattice points are counted but never enumerated; where it comes from: sizes |S|, phi(m), m read in the paper's text.
"""check2.py: exact check of three faces from the text of the paper.

usage: python3 check2.py paper.md [row ...]

rows: facet, B, face (the third record of Appendix A); a number m selects every
row with that m (so 385 selects the third one).  Default: all three rows.
exit code: 0 all equal, 1 some difference, 2 parse error / row not checked.
Python 3 standard library, integers and fractions only.
"""
import hashlib
import json
import os
import re
import sys
import traceback
from fractions import Fraction
from math import comb, gcd
from pathlib import Path


class ParseError(Exception):
    pass


class Stop(Exception):
    """A computed object the next steps need does not exist (a difference)."""


# ---------------------------------------------------------------- output

def fmt(v):
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, Fraction):
        if v.denominator == 1:
            return str(v.numerator)
        return "%d/%d" % (v.numerator, v.denominator)
    if isinstance(v, int):
        return str(v)
    if isinstance(v, (list, tuple)):
        return "(" + ", ".join(fmt(x) for x in v) + ")"
    if isinstance(v, dict):
        return " ".join("%s:%s" % (fmt(k), fmt(v[k])) for k in sorted(v))
    if isinstance(v, (set, frozenset)):
        return "{" + ", ".join(fmt(x) for x in sorted(v)) + "}"
    return str(v)


class Report:
    def __init__(self):
        self.n = 0
        self.bad = 0
        self.badlist = []

    def say(self, s=""):
        print(s, flush=True)

    def eq(self, label, where, computed, paper):
        self.n += 1
        self.say("[%d] %s  (paper.md line %s)" % (self.n, label, where))
        self.say("      computed: " + fmt(computed))
        self.say("      paper:    " + fmt(paper))
        same = computed == paper
        self.say("      equal:    " + fmt(same))
        if not same:
            self.bad += 1
            self.badlist.append("[%d] %s" % (self.n, label))
        return same

    def rel(self, label, where, left, sign, right):
        """a stated relation left SIGN right, both sides printed"""
        self.n += 1
        self.say("[%d] %s  (paper.md line %s)" % (self.n, label, where))
        self.say("      left:     " + fmt(left))
        self.say("      right:    " + fmt(right))
        if sign == "<=":
            ok = left <= right
        elif sign == "<":
            ok = left < right
        elif sign == ">=":
            ok = left >= right
        elif sign == ">":
            ok = left > right
        elif sign == "!=":
            ok = left != right
        elif sign == "subset":
            ok = set(left) <= set(right)
        elif sign == "in":
            ok = left in right
        else:
            raise AssertionError("unknown sign " + sign)
        self.say("      left %s right holds: %s" % (sign, fmt(ok)))
        if not ok:
            self.bad += 1
            self.badlist.append("[%d] %s" % (self.n, label))
        return ok


# ---------------------------------------------------------------- parsing

def parse_num(s):
    s = s.strip()
    m = re.fullmatch(r"([+-]?)\\frac(\d)(\d)", s)
    if not m:
        m = re.fullmatch(r"([+-]?)\\frac\{(\d+)\}\{(\d+)\}", s)
    if m:
        if int(m.group(3)) == 0:
            raise ParseError("zero denominator in " + repr(s))
        v = Fraction(int(m.group(2)), int(m.group(3)))
        return -v if m.group(1) == "-" else v
    if re.fullmatch(r"[+-]?\d+", s):
        return Fraction(int(s))
    raise ParseError("not a number: " + repr(s))


def parse_nums(s):
    return [parse_num(t) for t in s.split(",")]


def ints(tokens, line):
    out = []
    for t in tokens:
        if not re.fullmatch(r"-?\d+", t):
            raise ParseError("not an integer: %r (line %d)" % (t, line))
        out.append(int(t))
    return out


class Paper:
    def __init__(self, text, path=None):
        self.lines = text.split("\n")
        self.path = Path(path).resolve() if path else None
        self.items = []      # appendix: ("text", line, str) or ("code", line, [(line, str)])
        self._appendix()

    def find(self, rx):
        hits = []
        for i, s in enumerate(self.lines, 1):
            m = re.search(rx, s)
            if m:
                hits.append((m, i))
        if len(hits) != 1:
            raise ParseError("expected one line matching %r, found %d" % (rx, len(hits)))
        return hits[0]

    def on(self, line, rx):
        m = re.search(rx, self.lines[line - 1])
        if not m:
            raise ParseError("line %d does not match %r" % (line, rx))
        return m

    def _appendix(self):
        start = [i for i, s in enumerate(self.lines, 1) if s.startswith("# Appendix A")]
        if len(start) != 1:
            raise ParseError("expected one heading '# Appendix A', found %d" % len(start))
        incode, fence, block, bl = False, None, [], 0
        for i in range(start[0] + 1, len(self.lines) + 1):
            s = self.lines[i - 1]
            st = s.strip()
            if not incode and (st.startswith("```") or st == "$$"):
                incode, fence, block, bl = True, ("$$" if st == "$$" else "```"), [], i
            elif incode and ((fence == "$$" and st == "$$") or (fence == "```" and st.startswith("```"))):
                self.items.append(("code", bl, block))
                incode, fence = False, None
            elif incode:
                block.append((i, s))
            elif s.startswith("# "):
                break
            elif st:
                self.items.append(("text", i, st))
        if incode:
            raise ParseError("block opened at line %d is not closed" % bl)

    def section(self, rx):
        """(match, line, items) of the bold-headed record whose heading matches rx"""
        heads = [n for n, it in enumerate(self.items)
                 if it[0] == "text" and it[2].startswith("**The ")]
        hits = [n for n in heads if re.search(rx, self.items[n][2])]
        if len(hits) != 1:
            raise ParseError("expected one record of Appendix A matching %r, found %d"
                             % (rx, len(hits)))
        n = hits[0]
        later = [k for k in heads if k > n]
        end = later[0] if later else len(self.items)
        return re.search(rx, self.items[n][2]), self.items[n][1], self.items[n:end]

    def intext(self, sec, rx):
        hits = [(re.search(rx, it[2]), it[1]) for it in sec
                if it[0] == "text" and re.search(rx, it[2])]
        if len(hits) != 1:
            raise ParseError("expected one text line matching %r in the record, found %d"
                             % (rx, len(hits)))
        return hits[0]

    def code(self, sec, rx):
        hits = [n for n, it in enumerate(sec) if it[0] == "text" and re.search(rx, it[2])]
        if len(hits) != 1:
            raise ParseError("expected one text line matching %r in the record, found %d"
                             % (rx, len(hits)))
        n = hits[0]
        if n + 1 >= len(sec) or sec[n + 1][0] != "code":
            raise ParseError("no data block after line %d" % sec[n][1])
        # Collect consecutive display/code blocks attached to the same heading (e.g. stacked LaTeX matrix rows)
        merged = list(sec[n + 1][2])
        k = n + 2
        while k < len(sec) and sec[k][0] == "code":
            merged.append((sec[k][1], ""))
            merged.extend(sec[k][2])
            k += 1
        return re.search(rx, sec[n][2]), sec[n][1], merged


def _latex_arrays(code):
    """Extract list of LaTeX \\begin{array}...\\end{array} bodies as lists of (line, row_cells)."""
    raw = "\n".join(s for _, s in code)
    if r"\begin{array}" not in raw:
        return None
    arrays = []
    cur = None
    for ln, s in code:
        st = s.strip()
        if r"\begin{array}" in st:
            cur = []
            continue
        if r"\end{array}" in st:
            if cur is not None:
                arrays.append(cur)
                cur = None
            continue
        if cur is not None and "&" in st:
            if r"\hline" in st:
                continue
            row_str = st.split(r"\\")[0].strip()
            if not row_str:
                continue
            cur.append((ln, [c.strip() for c in row_str.split("&")]))
    return arrays


def flat_ints(code, indexed=False):
    arrays = _latex_arrays(code)
    if arrays is not None:
        out = []
        for arr in arrays:
            for ln, cells in arr:
                vals = cells[1:] if indexed else cells
                toks = [c for c in vals if c]
                out += ints(toks, ln)
        return out
    out = []
    for i, s in code:
        out += ints(s.split(), i)
    return out


def grid(code, shape, dots):
    """box table n1 blocks of n2 rows of n3 columns; None for a dot if dots"""
    arrays = _latex_arrays(code)
    if arrays is not None:
        blocks = []
        for arr in arrays:
            blk = []
            for ln, cells in arr:
                vals = cells[1:]  # drop row index j
                row = []
                for t in vals:
                    if dots and t in (".", r"\cdot"):
                        row.append(None)
                    else:
                        row += ints([t], ln)
                if len(row) != shape[2]:
                    raise ParseError("line %d has %d entries, the box needs %d" % (ln, len(row), shape[2]))
                blk.append(row)
            blocks.append(blk)
        if len(blocks) != shape[0]:
            raise ParseError("%d blocks, the box needs %d" % (len(blocks), shape[0]))
        for b in blocks:
            if len(b) != shape[1]:
                raise ParseError("a block has %d rows, the box needs %d" % (len(b), shape[1]))
        return blocks
    blocks, cur = [], []
    for i, s in code:
        if not s.strip():
            if cur:
                blocks.append(cur)
                cur = []
            continue
        row = []
        for t in s.split():
            if dots and t == ".":
                row.append(None)
            else:
                row += ints([t], i)
        if len(row) != shape[2]:
            raise ParseError("line %d has %d entries, the box needs %d" % (i, len(row), shape[2]))
        cur.append(row)
    if cur:
        blocks.append(cur)
    if len(blocks) != shape[0]:
        raise ParseError("%d blocks, the box needs %d" % (len(blocks), shape[0]))
    for b in blocks:
        if len(b) != shape[1]:
            raise ParseError("a block has %d rows, the box needs %d" % (len(b), shape[1]))
    return blocks


def table2(code, nrow, ncol, arr_index=0):
    arrays = _latex_arrays(code)
    if arrays is not None:
        arr = arrays[arr_index]
        rows = [ints(cells[1:], ln) for ln, cells in arr]
        if len(rows) != nrow or any(len(r) != ncol for r in rows):
            raise ParseError("the table is not %d x %d" % (nrow, ncol))
        return rows
    rows = [ints(s.split(), i) for i, s in code if s.strip()]
    if len(rows) != nrow or any(len(r) != ncol for r in rows):
        raise ParseError("the table is not %d x %d" % (nrow, ncol))
    return rows


def results_row(P, m, word):
    """the row of the table of Section 5 with this m whose route contains word"""
    hits = []
    for i, s in enumerate(P.lines, 1):
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip().strip("|").split("|")]
        if len(cells) != 7 or not re.fullmatch(r"\d+", cells[0]):
            continue
        if int(cells[0]) == m and word in cells[2]:
            hits.append((i, cells))
    if len(hits) != 1:
        raise ParseError("expected one table row with m = %d and %r, found %d"
                         % (m, word, len(hits)))
    i, c = hits[0]
    mn = re.fullmatch(r"\$(-?\d+)\$", c[5])
    if not mn or not re.fullmatch(r"\d+", c[3]) or not re.fullmatch(r"\d+", c[4]):
        raise ParseError("table row at line %d: |S|, h or min y not a number" % i)
    return {"line": i, "primes": ints([t.strip() for t in c[1].split(",")], i),
            "S": int(c[3]), "h": int(c[4]), "min": Fraction(int(mn.group(1)))}


def sec5(P):
    m, l = P.find(r"^Every (?:base )?face .* is given by an exact")
    e = P.on(l, r"generator \$a\$ with entries in \$\\\{(.*?)\\\}\$")
    d = P.on(l, r"\$d = (\d+)\$ divides an entry of each sign")
    mx = P.on(l, r"its maximum is \$(\d+)\$")
    th, tl = P.find(r"^\*\*Main theorem\.\*\* \*Let \$m\$ be odd with at least three distinct prime factors, "
                    r"and suppose \$(\d+) \\mid m\$ or \$(\d+) \\mid m\$")
    return {"line": l, "hyp": (int(th.group(1)), int(th.group(2))), "hyp_line": tl, "entries": set(parse_nums(e.group(1))), "d": int(d.group(1)),
            "max": Fraction(int(mx.group(1)))}


BOXCELL = r"the cell \$\(i, j, l\)\$ is \$\\zeta_\{(\d+)\}\^\{(\d+) i \+ (\d+) j \+ (\d+) l\}\$"


def load_facet(P):
    c = {"kind": "facet"}
    h, hl, sec = P.section(r"^\*\*The facet of \$C_\{(\d+)\}\$\.\*\* Values \$(\d+)y\(\\zeta\^j\)\$ "
                           r"for \$j = (\d+), \\dots, (\d+)\$ \(power basis")
    c["m"], c["den"] = int(h.group(1)), int(h.group(2))
    c["jrange"] = (int(h.group(3)), int(h.group(4)))
    c["head"] = hl
    _, _, code = P.code(sec, r"^\*\*The facet of ")
    c["basis"], c["basis_line"] = flat_ints(code, indexed=True), code[0][0] if code else hl
    e, el = P.find(r"^Exponents \$k\$ refer to \$\\zeta\^k = \\zeta_\{(\d+)\}\^k\$")
    if int(e.group(1)) != c["m"]:
        raise ParseError("line %d: exponents are not those of m = %d" % (el, c["m"]))
    r, rl, code = P.code(sec, r"^The relation \$a\$ on the (\d+) tight roots, as (?:exponent: coefficient|\$k : a_k\$) "
                              r"\(the other (\d+) tight roots have coefficient 0\):")
    c["rel_counts"], c["rel_line"] = (int(r.group(1)), int(r.group(2))), rl
    a = {}
    arrays = _latex_arrays(code)
    if arrays is not None:
        for arr in arrays:
            for ln, cells in arr:
                for t in cells:
                    if not t:
                        continue
                    q = re.fullmatch(r"(\d+):(-?\d+)", t)
                    if not q or int(q.group(1)) in a:
                        raise ParseError("line %d: bad or repeated token %r" % (ln, t))
                    a[int(q.group(1))] = int(q.group(2))
    else:
        for i, s in code:
            for t in s.split():
                q = re.fullmatch(r"(\d+):(-?\d+)", t)
                if not q or int(q.group(1)) in a:
                    raise ParseError("line %d: bad or repeated token %r" % (i, t))
                a[int(q.group(1))] = int(q.group(2))
    c["a_listed"] = a
    t, tl, code = P.code(sec, r"^The tight roots \(exponents \$k\$ with \$y\(\\zeta\^k\) = (\d+)\$\):")
    c["S"], c["S_line"], c["S_value"] = flat_ints(code, indexed=False), tl, Fraction(int(t.group(1)))
    if len(set(c["S"])) != len(c["S"]):
        raise ParseError("repeated exponent in the tight roots")
    _, al, code = P.code(sec, r"^The point \$\\alpha\$ in the power basis")
    c["alpha"], c["alpha_line"] = flat_ints(code, indexed=True), al

    _, l = P.find(r"^Appendix A gives a functional \$y\$ on \$V_\{\d+\}\$")
    c["t_line"] = l
    x = P.on(l, r"functional \$y\$ on \$V_\{(\d+)\}\$")
    if int(x.group(1)) != c["m"]:
        raise ParseError("line %d is about another m" % l)
    x = P.on(l, r"values on all (\d+) roots lie in \$\\\{(.*?)\\\}\$")
    c["t_m"], c["t_values"] = int(x.group(1)), set(parse_nums(x.group(2)))
    x = P.on(l, r"the maximum is \$(\d+)\$, and it is attained at exactly (\d+) roots")
    c["t_max"], c["t_att"] = Fraction(int(x.group(1))), int(x.group(2))
    c["t_S"] = int(P.on(l, r"\$\|S\| = (\d+)\$").group(1))
    x = P.on(l, r"The (\d+) vectors of \$S\$ in the power basis have rank (\d+) \(so \$F\$ is a facet\)")
    c["t_vecs"], c["t_rank"] = int(x.group(1)), int(x.group(2))
    x = P.on(l, r"of support (\d+), with entries in \$\\\{(.*?)\\\}\$")
    c["t_supp"], c["t_entries"] = int(x.group(1)), set(parse_nums(x.group(2)))
    x = P.on(l, r"the entries \$(-?\d+)\$ sit at \$\\zeta\^\{(\d+)\}\$ and \$\\zeta\^\{(\d+)\}\$ "
                r"and the entry \$(-?\d+)\$ at \$\\zeta\^\{(\d+)\}\$")
    c["t_big"] = [(int(x.group(1)), sorted([int(x.group(2)), int(x.group(3))])),
                  (int(x.group(4)), [int(x.group(5))])]
    c["d"], c["d_line"] = int(P.on(l, r"hold with \$d = (\d+)\$").group(1)), l

    _, l = P.find(r"^\*\*Proposition 1\.\*\*")
    c["p_line"] = l
    x = P.on(l, r"\$\\alpha = (\\frac[^ ]+) \\sum_\{a_w \\text\{ odd\}\} w\$, the sum over the (\d+) roots "
                r"of \$S\$ where \$a_w = \\pm (\d+)\$")
    c["p_coef"], c["p_odd"], c["p_abs"] = parse_num(x.group(1)), int(x.group(2)), int(x.group(3))
    c["p_y"] = Fraction(int(P.on(l, r"\$y\(\\alpha\) = (\d+)\$").group(1)))
    x = P.on(l, r"\$\\alpha \\in (\d+)\\,C_\{(\d+)\}\$, and \$\\alpha\$ is not a sum of (\d+) lattice points")
    if int(x.group(2)) != c["m"]:
        raise ParseError("line %d is about another m" % l)
    hs = [(int(x.group(1)), l), (int(x.group(3)), l)]
    x, l = P.find(r"^\*Proof\.\* This is Lemma E with \$d = (\d+)\$, \$c_w = ([^$]+)\$ on the odd entries "
                  r"and \$0\$ elsewhere, so \$h = (\d+)\$")
    c["q_line"], c["q_d"], c["q_c"] = l, int(x.group(1)), parse_num(x.group(2))
    hs.append((int(x.group(3)), l))
    x, l = P.find(r"^The point \$\\alpha\$ is \$\\sum_\{a_w = (-?\d+)\} w((?: [+-] \\zeta\^\{\d+\})+)\$")
    c["i_line"], c["i_val"] = l, int(x.group(1))
    c["i_terms"] = [(1 if s == "+" else -1, int(k))
                    for s, k in re.findall(r"([+-]) \\zeta\^\{(\d+)\}", x.group(2))]
    for rx in (r"an explicit point \$\\alpha \\in (\d+)\\,C_\{\d+\}\$ .*is not a sum of \$(\d+)\$ lattice",
               r"^\*\*Example\.\*\* .*satisfies \$\\alpha \\in (\d+)\\,C_\{\d+\}\$ and is not a sum of \$(\d+)\$ lattice",
               r"^- `C\d+_not_normal_unconditional`: there is \$\\alpha \\in (\d+)\\,C_\{\d+\}\$ that is not a sum "
               r"of \$(\d+)\$ lattice"):
        x, l = P.find(rx)
        hs += [(int(x.group(1)), l), (int(x.group(2)), l)]
    x, l = P.find(r"^- \$\\alpha \\in (\d+)\\,C_\{\d+\}\$;")
    hs.append((int(x.group(1)), l))
    c["hs"] = hs
    x, l = P.find(r"^- \$(\d+) y\(\\zeta\^k\) \\le (\d+)\$ for all \$k\$, and \$(\d+) y\(\\alpha\) = (\d+)\$")
    c["l_line"], c["l"] = l, tuple(int(x.group(n)) for n in (1, 2, 3, 4))
    x, l = P.find(r"^- no nonnegative integer vector on the (\d+) tight roots .*kernel of the "
                  r"\$(\d+) \\times (\d+)\$ matrix is spanned by \$a\$")
    c["k_line"], c["k"] = l, tuple(int(x.group(n)) for n in (1, 2, 3))
    c["row"] = results_row(P, c["m"], "facet")
    c["sec5"] = sec5(P)
    return c


def load_box_tables(P, c, sec, first):
    _, _, code = P.code(sec, first)
    c["Y"] = grid(code, c["n"], False)
    _, rl, code = P.code(sec, r"^The relation \$a\$ (?:on \$B\$ )?in the same ")
    c["A"], c["rel_line"] = grid(code, c["n"], True), rl


def load_B(P):
    c = {"kind": "B"}
    h, hl, sec = P.section(r"^\*\*The base face \$B\$ of \$(\d+) \\times (\d+) \\times (\d+)\$\.\*\* "
                           r"Values \$(\d+)\\,y\(i, j, l\)\$")
    c["n"] = tuple(int(h.group(k)) for k in (1, 2, 3))
    c["den"], c["head"] = int(h.group(4)), hl
    c["m"] = c["n"][0] * c["n"][1] * c["n"][2]
    x, l = P.find(r"^Exponents .*in the box layout " + BOXCELL)
    c["cell_line"], c["cell"] = l, tuple(int(x.group(k)) for k in (1, 2, 3, 4))
    load_box_tables(P, c, sec, r"^\*\*The base face ")
    n1, n2, n3 = c["n"]
    combined = [it for it in sec if it[0] == "text" and re.search(r"^The extenders \$W\$ ", it[2])]
    if combined:
        x, l, code = P.code(sec, r"^The extenders \$W\$ \(rows \$i = 0, 1, 2\$, columns \$j = 0, \\dots, (\d+)\$\) "
                                 r"for the third axis and \$V\$ \(rows \$i = 0, 1, 2\$, columns \$l = 0, \\dots, (\d+)\$\)")
        if int(x.group(1)) != n2 - 1 or int(x.group(2)) != n3 - 1:
            raise ParseError("line %d: columns of W or V do not match box axes" % l)
        c["W"], c["W_line"] = table2(code, n1, n2, arr_index=0), l
        c["V"], c["V_line"] = table2(code, n1, n3, arr_index=1), l
    else:
        x, l, code = P.code(sec, r"^The extender \$W\$ for the third axis \(rows \$i = 0, 1, 2\$, "
                                 r"columns \$j = 0, \\dots, (\d+)\$\):")
        if int(x.group(1)) != n2 - 1:
            raise ParseError("line %d: columns of W are not those of the second axis" % l)
        c["W"], c["W_line"] = table2(code, n1, n2), l
        x, l, code = P.code(sec, r"^The extender \$V\$ for the second axis \(rows \$i = 0, 1, 2\$, "
                                 r"columns \$l = 0, \\dots, (\d+)\$\):")
        if int(x.group(1)) != n3 - 1:
            raise ParseError("line %d: columns of V are not those of the third axis" % l)
        c["V"], c["V_line"] = table2(code, n1, n3), l
    x, l = P.intext(sec, r"^The vector \$z = \(([^)]*)\)\$")
    c["z"], c["z_line"] = parse_nums(x.group(1)), l
    if len(c["z"]) != n1:
        raise ParseError("z has %d entries, the first axis has size %d" % (len(c["z"]), n1))

    _, l = P.find(r"^\*\*The base face\.\*\*")
    c["t_line"] = l
    x = P.on(l, r"of the box \$(\d+) \\times (\d+) \\times (\d+)\$ \(a face of \$C_\{(\d+)\}\$\) with "
                r"\$\|S\| = (\d+)\$, \$y \\in \[(-?\d+), (-?\d+)\]\$, relation entries in \$\\\{(.*?)\\\}\$, "
                r"\$d = (\d+)\$ and \$h = (\d+)\$")
    c["t_n"] = tuple(int(x.group(k)) for k in (1, 2, 3))
    c["t_m"], c["t_S"] = int(x.group(4)), int(x.group(5))
    c["t_range"] = (Fraction(int(x.group(6))), Fraction(int(x.group(7))))
    c["t_entries"], c["d"], c["d_line"] = set(parse_nums(x.group(8))), int(x.group(9)), l
    c["hs"] = [(int(x.group(10)), l)]
    x = P.on(l, r"second axis of size \$(\d+)\$ and the third of size \$(\d+)\$: an extender \$W\$ "
                r"\(\$(\d+) \\times (\d+)\$\), an extender \$V\$ \(\$(\d+) \\times (\d+)\$\) and the vector "
                r"\$z = \(([^)]*)\)\$")
    c["t_axes"] = tuple(int(x.group(k)) for k in (1, 2))
    c["t_Wshape"] = tuple(int(x.group(k)) for k in (3, 4))
    c["t_Vshape"] = tuple(int(x.group(k)) for k in (5, 6))
    c["t_z"] = parse_nums(x.group(7))
    x = P.on(l, r"meets all \$(\d+)\$ slices of the third axis and all \$(\d+)\$ slices of the second axis")
    c["t_slices"] = (int(x.group(1)), int(x.group(2)))
    x = P.on(l, r"are \$\(([^)]*)\)\$ for \$\(s,t\) = \(([+-]),([+-])\)\$, \$\(([^)]*)\)\$ for "
                r"\$\(([+-]),([+-])\)\$, and \$0\$ for \$\(([+-]),([+-])\)\$ and \$\(([+-]),([+-])\)\$")
    sg = {"+": 1, "-": -1}
    c["corner"] = {(sg[x.group(2)], sg[x.group(3)]): parse_nums(x.group(1)),
                   (sg[x.group(5)], sg[x.group(6)]): parse_nums(x.group(4)),
                   (sg[x.group(7)], sg[x.group(8)]): [Fraction(0)] * n1,
                   (sg[x.group(9)], sg[x.group(10)]): [Fraction(0)] * n1}
    if len(c["corner"]) != 4:
        raise ParseError("line %d: the four corner sign pairs are not distinct" % l)
    c["row"] = results_row(P, c["m"], "base face")
    c["sec5"] = sec5(P)
    c["t_max"] = None
    return c


def load_face(P):
    c = {"kind": "face"}
    h, hl, sec = P.section(r"^\*\*The face of \$(\d+) \\times (\d+) \\times (\d+)\$\.\*\* Here " + BOXCELL +
                           r"\. (?:Values|The full \$5 \\times 7 \\times 11\$ scaled rational functional) \$(\d+)\\,y\(i, j, l\)\$")
    c["n"] = tuple(int(h.group(k)) for k in (1, 2, 3))
    c["cell"], c["cell_line"] = tuple(int(h.group(k)) for k in (4, 5, 6, 7)), hl
    c["den"], c["head"] = int(h.group(8)), hl
    c["m"] = c["n"][0] * c["n"][1] * c["n"][2]
    jm = re.search(r"`(code/certificates/[^`]+\.json)`", sec[0][2])
    if jm:
        if P.path is None:
            raise ParseError("need paper path to resolve %s" % jm.group(1))
        cert_path = P.path.parent / jm.group(1)
        if not cert_path.is_file():
            raise ParseError("certificate JSON not found: %s" % cert_path)
        cert = json.loads(cert_path.read_text(encoding="utf-8"))
        c["Y"] = cert["y_scaled"]
        c["A"] = cert["a_grid"]
        c["rel_line"] = hl
        x, _ = P.intext(sec, r"maximum \$(\d+)\$ .* minimum is \$(-?\d+) \\cdot (\d+)")
        c["app_max"], c["app_min"] = int(x.group(1)), int(x.group(2)) * int(x.group(3))
        # Also verify every tight cell printed in Appendix A.3 matches c385_face.json!
        _, _, tbl_code = P.code(sec, r"^\*\*The face of ")
        arrays = _latex_arrays(tbl_code)
        if not arrays:
            raise ParseError("expected LaTeX tight-cell table for 385 face")
        printed = {}
        for ln, cells in arrays[0]:
            if len(cells) % 3 != 0:
                raise ParseError("line %d: expected triples (i,j,l), k, a" % ln)
            for g in range(0, len(cells), 3):
                mcell = re.fullmatch(r"\((\d+),(\d+),(\d+)\)", cells[g])
                if not mcell:
                    raise ParseError("line %d: bad cell %r" % (ln, cells[g]))
                ci, cj, cl = int(mcell.group(1)), int(mcell.group(2)), int(mcell.group(3))
                exp_val, a_val = int(cells[g + 1]), int(cells[g + 2])
                if (c["cell"][1] * ci + c["cell"][2] * cj + c["cell"][3] * cl) % c["m"] != exp_val:
                    raise ParseError("line %d: exponent mismatch for (%d,%d,%d)" % (ln, ci, cj, cl))
                printed[(ci, cj, cl)] = a_val
        from_json = {(i, j, l): c["A"][i][j][l]
                     for i in range(c["n"][0]) for j in range(c["n"][1]) for l in range(c["n"][2])
                     if c["A"][i][j][l] is not None}
        if printed != from_json:
            raise ParseError("Appendix A.3 tight-cell table differs from %s" % jm.group(1))
    else:
        x, _ = P.intext(sec, r"The maximum \$(\d+)\$ is attained exactly on \$S\$, and the minimum is "
                             r"\$(-?\d+) \\cdot (\d+)\$")
        c["app_max"], c["app_min"] = int(x.group(1)), int(x.group(2)) * int(x.group(3))
        load_box_tables(P, c, sec, r"^\*\*The face of ")
    x, l = P.find(r"^The face at \$(\d+) = (\d+) \\cdot (\d+) \\cdot (\d+)\$")
    c["t_line"], c["t_m"] = l, int(x.group(1))
    c["t_n"] = tuple(int(x.group(k)) for k in (2, 3, 4))
    x = P.on(l, r"Its relation has support (\d+) with \$d = (\d+)\$, and its rank is \$(\d+)\$, one less than")
    c["t_supp"], c["d"], c["d_line"], c["t_rank"] = int(x.group(1)), int(x.group(2)), l, int(x.group(3))
    x, l = P.find(r"^If \$3 \\nmid m\$ and \$(\d+) \\mid m\$, then \$(\d+)\$ is the smallest prime of \$m\$\. "
                  r"Appendix A gives a Lemma E face of the box \$(\d+) \\times (\d+) \\times (\d+)\$.*"
                  r"Lemma T with \$p = (\d+)\$, \$q = (\d+)\$, \$r = (\d+)\$")
    c["pf_line"] = l
    c["pf"] = tuple(int(x.group(k)) for k in range(1, 9))
    c["hs"] = []
    c["row"] = results_row(P, c["m"], "face of Appendix A")
    c["sec5"] = sec5(P)
    return c


# ---------------------------------------------------------------- arithmetic

def factor(n):
    out, p = [], 2
    while p * p <= n:
        while n % p == 0:
            out.append(p)
            n //= p
        p += 1
    if n > 1:
        out.append(n)
    return out


def poly_mul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return r


def poly_div(a, b):
    """exact quotient of integer polynomials (low degree first), b monic"""
    if b[-1] != 1:
        raise Stop("divisor is not monic")
    a, db = a[:], len(b) - 1
    q = [0] * (len(a) - db)
    for i in range(len(q) - 1, -1, -1):
        t = a[i + db]
        q[i] = t
        if t:
            for j, y in enumerate(b):
                a[i + j] -= t * y
    if any(a):
        raise Stop("polynomial division is not exact")
    return q


def xn_minus_1(n):
    return [-1] + [0] * (n - 1) + [1]


def cyclotomic(n, memo):
    """Phi_n = (x^n - 1) / product of Phi_d over the proper divisors d of n"""
    if n not in memo:
        f = xn_minus_1(n)
        for d in range(1, n):
            if n % d == 0:
                f = poly_div(f, cyclotomic(d, memo))
        memo[n] = f
    return memo[n]


def moebius(n):
    f = factor(n)
    if len(set(f)) != len(f):
        return 0
    return -1 if len(f) % 2 else 1


def reduction_table(m, phi_poly):
    """rows x^k mod Phi_m, k = 0..m (row m is x^m)"""
    n = len(phi_poly) - 1
    v = [1] + [0] * (n - 1)
    rows = []
    for _ in range(m + 1):
        rows.append(tuple(v))
        t = v[-1]
        v = [0] + v[:-1]
        if t:
            for j in range(n):
                v[j] -= t * phi_poly[j]
    return rows


def rank_bareiss(M):
    """rank of an integer matrix, fraction-free; every division is checked exact"""
    M = [list(r) for r in M]
    if not M:
        return 0
    nr, nc, rk, prev = len(M), len(M[0]), 0, 1
    for col in range(nc):
        if rk == nr:
            break
        piv = None
        for r in range(rk, nr):
            if M[r][col]:
                piv = r
                break
        if piv is None:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        p, prow = M[rk][col], M[rk]
        for r in range(rk + 1, nr):
            row, f = M[r], M[r][col]
            for c in range(col + 1, nc):
                q, rem = divmod(row[c] * p - f * prow[c], prev)
                if rem:
                    raise Stop("inexact division in the fraction-free elimination")
                row[c] = q
            row[col] = 0
        prev = p
        rk += 1
    return rk


def rref(rows, npiv):
    """reduced row echelon form over Q; pivots only in the first npiv columns"""
    M = [[Fraction(x) for x in r] for r in rows]
    piv, rk = [], 0
    for col in range(npiv):
        p = None
        for r in range(rk, len(M)):
            if M[r][col] != 0:
                p = r
                break
        if p is None:
            continue
        M[rk], M[p] = M[p], M[rk]
        inv = 1 / M[rk][col]
        M[rk] = [x * inv if x else x for x in M[rk]]
        prow = M[rk]
        for r in range(len(M)):
            if r != rk and M[r][col] != 0:
                f = M[r][col]
                M[r] = [x - f * y if y else x for x, y in zip(M[r], prow)]
        piv.append(col)
        rk += 1
    return M, piv


def kernel(rows, n):
    M, piv = rref(rows, n)
    basis = []
    for free in range(n):
        if free in piv:
            continue
        v = [Fraction(0)] * n
        v[free] = Fraction(1)
        for r, p in enumerate(piv):
            v[p] = -M[r][free]
        basis.append(v)
    return basis, len(piv)


def solve(rows, n):
    """rows have n unknowns then the right side; (solution with free unknowns 0 or None, number of free unknowns)"""
    M, piv = rref(rows, n)
    for r in range(len(piv), len(M)):
        if M[r][n] != 0:
            return None, n - len(piv)
    v = [Fraction(0)] * n
    for r, p in enumerate(piv):
        v[p] = M[r][n]
    return v, n - len(piv)


def primitive(v):
    den = 1
    for x in v:
        den = den * x.denominator // gcd(den, x.denominator)
    w = [int(x * den) for x in v]
    g = 0
    for x in w:
        g = gcd(g, x)
    if g == 0:
        raise Stop("zero vector")
    w = [x // g for x in w]
    for x in w:
        if x:
            return w if x > 0 else [-t for t in w]
    raise Stop("zero vector")


def combine(coef, rows, n):
    """sum of coef[k] * rows[k]"""
    out = [Fraction(0)] * n
    for k, t in coef.items():
        if t:
            for j, x in enumerate(rows[k]):
                if x:
                    out[j] += t * x
    return out


# ---------------------------------------------------------------- the checks

def check_points(rep, c):
    m = c["m"]
    rep.say("-- 1a. m, Phi_m, the points")
    f = factor(m)
    rep.say("   m = %d, prime factors (trial division) %s" % (m, fmt(f)))
    rep.eq("m is odd", 25, m % 2 == 1, True)
    rep.eq("number of distinct primes of m is at least 3", 25, len(set(f)) >= 3, True)
    hyp = c["sec5"]["hyp"]
    rep.eq("%d | m or %d | m (remainders %d, %d)" % (hyp + (m % hyp[0], m % hyp[1])), c["sec5"]["hyp_line"],
           m % hyp[0] == 0 or m % hyp[1] == 0, True)
    rep.eq("primes of m, and the table's", c["row"]["line"], f, c["row"]["primes"])
    n = 1
    for p in sorted(set(f)):
        n *= (p - 1) * p ** (f.count(p) - 1)
    Phi = cyclotomic(m, {})
    rep.say("   Phi_m by exact division, coefficients from x^0: " + fmt(Phi))
    rep.eq("degree of Phi_m, and phi(m) = product of (p-1)p^(e-1)", 21, len(Phi) - 1, n)
    lhs, rhs = Phi, [1]
    for d in range(1, m + 1):
        if m % d == 0:
            mu = moebius(d)
            if mu == -1:
                lhs = poly_mul(lhs, xn_minus_1(m // d))
            elif mu == 1:
                rhs = poly_mul(rhs, xn_minus_1(m // d))
    rep.eq("Moebius identity: Phi_m times product of (x^(m/d)-1) over mu(d)=-1, against product over mu(d)=1",
           161, lhs, rhs)
    T = reduction_table(m, Phi)
    rep.eq("x^m mod Phi_m is 1", 161, list(T[m]), [1] + [0] * (n - 1))
    R = T[:m]
    rep.eq("x^0..x^(phi-1) are the unit vectors (so the roots generate L_m = Z^phi)", 21,
           all(R[k][j] == (1 if j == k else 0) for k in range(n) for j in range(n)), True)
    rep.eq("number of distinct points x^k mod Phi_m, k = 0..m-1", 21, len(set(R)), m)
    rep.say("   [not computed: Phi_m is irreducible (classical); every root is a vertex of C_m (paper.md 33, 190, cited)]")
    c["phi"], c["R"], c["f"] = n, R, f


def coset_sums(y, m, p):
    q = m // p
    return [sum((y[(k + q * t) % m] for t in range(p)), Fraction(0)) for k in range(q)]


def check_functional_facet(rep, c):
    m, n, R = c["m"], c["phi"], c["R"]
    rep.say("-- 1b. the functional (values on the power basis, divided by %d)" % c["den"])
    rep.eq("power basis exponents of the data", c["head"], (0, n - 1), c["jrange"])
    if len(c["basis"]) != n:
        raise ParseError("line %d: %d values, the power basis has %d" % (c["basis_line"], len(c["basis"]), n))
    if len(c["alpha"]) != n:
        raise ParseError("line %d: alpha has %d coordinates, needs %d" % (c["alpha_line"], len(c["alpha"]), n))
    if any(k >= m for k in c["S"]) or any(k >= m for k in c["a_listed"]):
        raise ParseError("an exponent is not below m")
    yb = [Fraction(v, c["den"]) for v in c["basis"]]
    y = [sum((yb[j] * R[k][j] for j in range(n) if R[k][j]), Fraction(0)) for k in range(m)]
    for k in range(m):
        rep.say("   y(zeta^%d) = %s" % (k, fmt(y[k])))
    rep.eq("number of roots on which y is given", c["t_line"], len(y), c["t_m"])
    for p in sorted(set(c["f"])):
        rep.eq("sums of y over the %d cosets of mu_%d" % (m // p, p), 49, coset_sums(y, m, p),
               [Fraction(0)] * (m // p))
    rep.rel("set of values of y, and the paper's set", c["t_line"], set(y), "subset", c["t_values"])
    rep.eq("maximum of y on the roots", c["t_line"], max(y), c["t_max"])
    rep.eq("number of roots where the maximum is attained", c["t_line"],
           sum(1 for v in y if v == max(y)), c["t_att"])
    mult, bound, mult2, yalpha = c["l"]
    for k in range(m):
        if mult * y[k] > bound:
            rep.say("   larger: %d y(zeta^%d) = %s" % (mult, k, fmt(mult * y[k])))
    rep.rel("max of %d y(zeta^k), all k, and the bound" % mult, c["l_line"], mult * max(y), "<=", Fraction(bound))
    c["y"] = y
    c["paper_S"] = sorted(c["S"])
    c["paper_a"] = dict((k, c["a_listed"].get(k, 0)) for k in c["paper_S"])
    stray = sorted(k for k in c["a_listed"] if k not in c["paper_a"])
    rep.eq("exponents of the listed relation outside the listed tight roots", c["rel_line"], stray, [])
    rep.eq("listed tight roots, and roots without a coefficient in the list", c["rel_line"],
           (len(c["S"]), len(c["S"]) - len(c["a_listed"])), c["rel_counts"])


def check_functional_box(rep, c):
    m, n, R, den = c["m"], c["phi"], c["R"], c["den"]
    n1, n2, n3 = c["n"]
    rep.say("-- 1b. the functional (a table on the box %d x %d x %d, divided by %d)" % (n1, n2, n3, den))
    rep.eq("sizes of the box are the primes of m, the first is the smallest", 49, list(c["n"]), c["f"])
    rep.eq("sizes of the box, Appendix A against the text", c["t_line"], c["n"], c["t_n"])
    rep.eq("m in the text", c["t_line"], m, c["t_m"])
    rep.eq("(m, m/n1, m/n2, m/n3), and the root of the cell (i, j, l)", c["cell_line"],
           (m, m // n1, m // n2, m // n3), c["cell"])
    e = {}
    for i in range(n1):
        for j in range(n2):
            for l in range(n3):
                e[(i, j, l)] = (c["cell"][1] * i + c["cell"][2] * j + c["cell"][3] * l) % m
    cell = dict((v, k) for k, v in e.items())
    if not rep.eq("cells to exponents is a bijection: number of exponents hit", 49, len(cell), m):
        raise Stop("the cells do not give all roots")
    c["e"], c["cellof"] = e, cell
    tab = dict((x, Fraction(c["Y"][x[0]][x[1]][x[2]], den)) for x in e)
    yb = [tab[cell[k]] for k in range(n)]
    y = [sum((yb[j] * R[k][j] for j in range(n) if R[k][j]), Fraction(0)) for k in range(m)]
    rep.say("   the functional is fixed by its values on the power basis, read from the table; on every root:")
    for k in range(m):
        rep.say("   k=%d cell=%s  functional %s  table %s  equal %s"
                % (k, fmt(cell[k]), fmt(y[k]), fmt(tab[cell[k]]), fmt(y[k] == tab[cell[k]])))
    rep.eq("number of roots where functional and table agree", 131,
           sum(1 for k in range(m) if y[k] == tab[cell[k]]), m)
    rep.eq("line sums, axis 1 (one per (j, l))", 49,
           [sum(tab[(i, j, l)] for i in range(n1)) for j in range(n2) for l in range(n3)],
           [Fraction(0)] * (n2 * n3))
    rep.eq("line sums, axis 2 (one per (i, l))", 49,
           [sum(tab[(i, j, l)] for j in range(n2)) for i in range(n1) for l in range(n3)],
           [Fraction(0)] * (n1 * n3))
    rep.eq("line sums, axis 3 (one per (i, j))", 49,
           [sum(tab[(i, j, l)] for l in range(n3)) for i in range(n1) for j in range(n2)],
           [Fraction(0)] * (n1 * n2))
    rep.rel("Lemma T's bound: min y >= -(p-1), p the first size", 109, min(tab.values()), ">=", Fraction(1 - n1))
    if c["kind"] == "B":
        rep.eq("[min y, max y], and the paper's interval (the maximum is 1; the table's minimum is checked below)",
               c["t_line"], (min(y), max(y)), c["t_range"])
    else:
        rep.eq("maximum of %d y" % den, c["head"], max(y) * den, Fraction(c["app_max"]))
        rep.eq("minimum of %d y" % den, c["head"], min(y) * den, Fraction(c["app_min"]))
        pf = c["pf"]
        rep.eq("(m, smallest prime, box sizes, p, q, r) of the proof", c["pf_line"],
               (m, min(c["f"])) + c["n"] + c["n"], pf)
    c["y"] = y
    c["paper_S"] = sorted(e[x] for x in e if c["A"][x[0]][x[1]][x[2]] is not None)
    c["paper_a"] = dict((e[x], c["A"][x[0]][x[1]][x[2]]) for x in e
                        if c["A"][x[0]][x[1]][x[2]] is not None)


def check_tight(rep, c):
    y, row = c["y"], c["row"]
    rep.say("-- 1c. maximum, tight set")
    rep.eq("maximum of y (the normalisation max = 1)", c["sec5"]["line"], max(y), c["sec5"]["max"])
    rep.eq("minimum of y, and the table's", row["line"], min(y), row["min"])
    S = [k for k in range(c["m"]) if y[k] == 1]
    rep.say("   tight set computed, exponents: " + fmt(S))
    if c["kind"] != "facet":
        rep.say("   tight set computed, cells: " + fmt([c["cellof"][k] for k in S]))
    rep.eq("S = {y = 1}, and the paper's S", c["S_line"] if c["kind"] == "facet" else c["rel_line"],
           S, c["paper_S"])
    rep.eq("|S|, and the table's", row["line"], len(S), row["S"])
    if "t_S" in c:
        rep.eq("|S|, and the text's", c["t_line"], len(S), c["t_S"])
    if c["kind"] == "facet":
        rep.eq("value of y on the listed tight roots", c["S_line"],
               sorted(set(y[k] for k in c["paper_S"])), [c["S_value"]])
    rep.rel("the origin is not in F: y(0) and 1", 33, Fraction(0), "!=", Fraction(1))
    if not S:
        raise Stop("S is empty")
    c["S_c"] = S


def check_relation(rep, c):
    S, R, n = c["S_c"], c["R"], c["phi"]
    rep.say("-- 2. rank of S and the relations (matrix %d x %d)" % (n, len(S)))
    rk = rank_bareiss([R[k] for k in S])
    if "t_rank" in c:
        rep.eq("rank of S (fraction-free elimination, rows = roots)", c["t_line"], rk, c["t_rank"])
    else:
        rep.eq("rank of S (fraction-free elimination), and |S|-1 (the paper states no rank for this row)",
               39, rk, len(S) - 1)
    basis, rk2 = kernel([[R[k][j] for k in S] for j in range(n)], len(S))
    rep.eq("rank by the rational elimination of the transposed matrix agrees", 39, rk2, rk)
    if c["kind"] == "facet":
        rep.eq("(vectors, rank)", c["t_line"], (len(S), rk), (c["t_vecs"], c["t_rank"]))
        w0 = R[S[0]]
        aff = rank_bareiss([[x - z for x, z in zip(R[k], w0)] for k in S[1:]])
        rep.eq("dimension of F (rank of the differences), and phi(m) - 1 (F is a facet)", c["t_line"], aff, n - 1)
        rep.eq("(tight roots, size of the matrix)", c["k_line"], (len(S), n, len(S)), c["k"])
    if c["kind"] == "face":
        rep.eq("rank is one less than |S|", c["t_line"], rk, len(S) - 1)
    if not rep.eq("dimension of the relation space (H2)", 40, len(basis), 1):
        raise Stop("the relations do not form a line; the remaining claims need one")
    g = primitive(basis[0])
    a = dict(zip(S, g))
    pa = c["paper_a"]
    rep.say("   primitive generator computed: " + fmt(a))
    if sorted(pa) == S and [pa[k] for k in S] == [-x for x in g]:
        rep.say("   the paper's generator is the opposite one; the computed one is negated from here on")
        a = dict((k, -v) for k, v in a.items())
    rep.eq("the relation a (up to the sign stated above)", c["rel_line"], a, pa)
    res = combine(a, R, n)
    rep.eq("sum of a_w w in the power basis", 35, res, [Fraction(0)] * n)
    res = combine(dict((k, v) for k, v in pa.items()), R, n)
    rep.eq("sum of a_w w with the paper's a", c["rel_line"], res, [Fraction(0)] * n)
    g0 = 0
    for v in pa.values():
        g0 = gcd(g0, v)
    rep.eq("gcd of the paper's a (primitive)", 40, g0, 1)
    rep.eq("sum of the entries of a", 35, sum(a.values()), 0)
    supp = [k for k in S if a[k]]
    rep.say("   support %d, multiplicities of the entries: %s"
            % (len(supp), fmt(dict((v, sum(1 for k in S if a[k] == v)) for v in set(a.values())))))
    rep.rel("set of entries of a, and Section 5's set", c["sec5"]["line"], set(Fraction(v) for v in a.values()),
            "subset", c["sec5"]["entries"])
    if "t_supp" in c:
        rep.eq("size of the support of a", c["t_line"], len(supp), c["t_supp"])
    if "t_entries" in c:
        rep.eq("set of nonzero entries of a, and the text's set", c["t_line"],
               set(Fraction(a[k]) for k in supp), c["t_entries"])
    if c["kind"] == "facet":
        for val, places in c["t_big"]:
            rep.eq("exponents where a = %d" % val, c["t_line"], [k for k in S if a[k] == val], places)
        rep.eq("number of tight roots with coefficient 0", c["rel_line"], len(S) - len(supp), c["rel_counts"][1])
    c["a"] = a

    if c["kind"] != "facet":
        n1, n2, n3 = c["n"]
        A = [[[a.get(c["e"][(i, j, l)], 0) for l in range(n3)] for j in range(n2)] for i in range(n1)]
        c["Atab"] = A
        bad = []
        for i in range(n1):
            for j in range(n2):
                for l in range(n3):
                    p = A[0][j][l]
                    q = A[i][0][l] - A[0][0][l]
                    cc = A[i][j][0] - A[0][j][0] - A[i][0][0] + A[0][0][0]
                    if A[i][j][l] != p + q + cc:
                        bad.append((i, j, l))
        rep.say("   p(j,l) = a(0,j,l):                         " + fmt(A[0]))
        rep.say("   q(i,l) = a(i,0,l)-a(0,0,l):                "
                + fmt([[A[i][0][l] - A[0][0][l] for l in range(n3)] for i in range(n1)]))
        rep.say("   c(i,j) = a(i,j,0)-a(0,j,0)-a(i,0,0)+a(0,0,0): "
                + fmt([[A[i][j][0] - A[0][j][0] - A[i][0][0] + A[0][0][0] for j in range(n2)] for i in range(n1)]))
        rep.eq("cells where a(i,j,l) = p(j,l) + q(i,l) + c(i,j) fails (a is a sum of line indicators)", 49, bad, [])


def check_lattice(rep, c):
    S, R, n, m, a, d, y = c["S_c"], c["R"], c["phi"], c["m"], c["a"], c["d"], c["y"]
    rep.say("-- 3. the lattice L_m = Z[zeta_m] = Z^phi in the power basis (paper.md 21), d, alpha, h")
    top = max(abs(v) for v in a.values())
    ds = [t for t in range(2, top + 1)
          if any(v > 0 and v % t == 0 for v in a.values()) and any(v < 0 and v % t == 0 for v in a.values())]
    rep.say("   every d >= 2 that divides a positive and a negative entry of a: " + fmt(ds))
    rep.rel("(H3) the paper's d, and that list", c["d_line"], d, "in", ds)
    rep.eq("d in Section 5", c["sec5"]["line"], d, c["sec5"]["d"])
    pos = [k for k in S if a[k] > 0 and a[k] % d == 0]
    neg = [k for k in S if a[k] < 0 and a[k] % d == 0]
    rep.say("   positive entries divisible by d at %s, negative ones at %s" % (fmt(pos), fmt(neg)))
    cw = dict((k, Fraction(a[k] % d, d)) for k in S)
    rep.say("   c_w = (a_w mod d)/d: " + fmt(cw))
    h = sum(cw.values(), Fraction(0))
    rep.eq("h = sum of c_w, and the table's h", c["row"]["line"], h, Fraction(c["row"]["h"]))
    for v, l in c["hs"]:
        rep.eq("h, and the paper's number", l, h, Fraction(v))
    rep.rel("h is positive", 43, h, ">", Fraction(0))
    rep.eq("denominator of h", 43, h.denominator, 1)
    alpha = combine(cw, R, n)
    rep.say("   alpha = sum of c_w w, power basis: " + fmt(alpha))
    rep.eq("alpha in L_m: largest denominator of its coordinates", 43, max(x.denominator for x in alpha), 1)
    z = dict((k, Fraction(a[k] % d - a[k], d)) for k in S)
    rep.eq("largest denominator of (r_w - a_w)/d", 45, max(v.denominator for v in z.values()), 1)
    rep.eq("sum of ((r_w - a_w)/d) w, and alpha", 45, combine(z, R, n), alpha)
    rep.eq("sum of (r_w - a_w)/d, and h", 45, sum(z.values(), Fraction(0)), h)
    rep.rel("alpha in hF: smallest c_w >= 0 (c_w supported on S, sum h)", 45, min(cw.values()), ">=", Fraction(0))
    rep.eq("alpha/h is a convex combination of S: sum of c_w/h", 45, sum((v / h for v in cw.values()), Fraction(0))
           if h else Fraction(0), Fraction(1))
    ya = sum((alpha[j] * y[j] for j in range(n)), Fraction(0))
    rep.eq("y(alpha), from the coordinates of alpha, and h", 45, ya, h)
    if c["kind"] == "facet":
        rep.eq("alpha, and Appendix A's alpha", c["alpha_line"], alpha, [Fraction(v) for v in c["alpha"]])
        rep.eq("y(alpha)", c["p_line"], ya, c["p_y"])
        mult, bound, mult2, val = c["l"]
        rep.eq("%d y(alpha)" % mult2, c["l_line"], mult2 * ya, Fraction(val))
        odd = [k for k in S if a[k] % 2]
        rep.eq("number of odd entries", c["p_line"], len(odd), c["p_odd"])
        rep.eq("absolute values of the odd entries", c["p_line"], sorted(set(abs(a[k]) for k in odd)), [c["p_abs"]])
        rep.eq("Proposition 1's alpha (coefficient times the sum of the odd entries' roots), and alpha", c["p_line"],
               combine(dict((k, c["p_coef"]) for k in odd), R, n), alpha)
        rep.eq("(d, c_w on the odd entries, c_w elsewhere)", c["q_line"],
               (d, sorted(set(cw[k] for k in odd)), sorted(set(cw[k] for k in S if k not in odd))),
               (c["q_d"], [c["q_c"]], [Fraction(0)]))
        comb_ = dict((k, Fraction(0)) for k in range(m))
        for k in S:
            if a[k] == c["i_val"]:
                comb_[k] += 1
        for s, k in c["i_terms"]:
            comb_[k] += s
        rep.eq("the integer combination of the text (sum over a_w = %d, then %s), and alpha"
               % (c["i_val"], fmt(c["i_terms"])), c["i_line"], combine(comb_, R, n), alpha)
    else:
        rep.say("   [the paper prints no coordinates of alpha for this row: nothing to compare]")

    rep.say("-- 3b. no decomposition into h lattice points of C_m")
    hi_ = int(h)
    rep.say("   size of an exhaustive search: multisets of %d of the %d lattice points (roots and 0): %d; "
            "of %d of the %d tight roots: %d" % (hi_, m + 1, comb(m + hi_, hi_), hi_, len(S), comb(len(S) + hi_ - 1, hi_)))
    rep.say("   NOT SEARCHED (too large). What follows is the paper's CERTIFICATE, checked step by step.")
    rep.say("   step 1 [cited, not computed]: the lattice points of C_m are the roots and 0 (paper.md 47, Corollary 9 of [BH06])")
    off = [y[k] for k in range(m) if k not in set(S)] + [Fraction(0)]
    rep.say("   step 2: a sum of h lattice points equal to alpha has total y = h, each term at most 1")
    rep.rel("largest y on the roots outside S and on 0, and 1 (so every term is in S)", 33, max(off), "<", Fraction(1))
    rep.eq("y(alpha) = h", 33, ya, h)
    rep.say("   step 3: all rational n on S with sum of n_w w = alpha, by elimination (matrix %d x %d)" % (n, len(S) + 1))
    part, free = solve([[R[k][j] for k in S] + [alpha[j]] for j in range(n)], len(S))
    if not rep.eq("the system has a solution", 45, part is not None, True):
        raise Stop("no solution")
    if not rep.eq("free parameters of the solution", 45, free, 1):
        raise Stop("more than one parameter")
    rep.say("   particular solution p: " + fmt(dict(zip(S, part))))
    rep.eq("sum of p_w w, and alpha", 45, combine(dict(zip(S, part)), R, n), alpha)
    rep.say("   step 4: n = p + t a >= 0; bound on t from each entry")
    lo, hi, flat = None, None, []
    for k, p in zip(S, part):
        if a[k] == 0:
            flat.append(p)
            rep.say("   w=%d: n_w = %s for every t" % (k, fmt(p)))
            continue
        b = -p / a[k]
        rep.say("   w=%d: %s + (%d) t >= 0 gives t %s %s" % (k, fmt(p), a[k], ">=" if a[k] > 0 else "<=", fmt(b)))
        if a[k] > 0:
            lo = b if lo is None or b > lo else lo
        else:
            hi = b if hi is None or b < hi else hi
    if flat:
        rep.rel("smallest n_w on the entries that do not depend on t", 45, min(flat), ">=", Fraction(0))
    if lo is None or hi is None:
        rep.eq("t is bounded on both sides", 45, False, True)
        raise Stop("t is unbounded")
    rep.say("   t lies in [%s, %s]" % (fmt(lo), fmt(hi)))
    if not rep.eq("the interval for t is one point: lower end, upper end", 45, lo, hi):
        raise Stop("more than one candidate, the paper's argument gives one")
    rep.say("   step 5: search over the remaining candidates, size 1")
    nvec = dict((k, p + lo * a[k]) for k, p in zip(S, part))
    rep.say("   the only nonnegative rational solution n: " + fmt(nvec))
    rep.eq("n, and c", 45, nvec, cw)
    rep.eq("sum of n_w, and h", 45, sum(nvec.values(), Fraction(0)), h)
    nonint = [k for k in S if nvec[k].denominator != 1]
    rep.say("   entries of n that are not integers: %d, at %s" % (len(nonint), fmt(nonint)))
    rep.rel("number of non-integer entries of n is positive, so no decomposition exists", 45, len(nonint), ">", 0)
    rep.say("   step 6: Lemma E's own argument, entry by entry")
    for k in (pos[:1] + neg[:1]):
        rep.eq("c_w at the entry %d of a, w = %d" % (a[k], k), 45, cw[k], Fraction(0))
    rep.eq("some entry of a is not divisible by d", 45, any(v % d for v in a.values()), True)


def congruent2(M):
    """mixed differences of a 2D table; all zero iff it is rho_i + gamma_j"""
    return [M[i][j] - M[0][j] - M[i][0] + M[0][0] for i in range(1, len(M)) for j in range(1, len(M[0]))]


def components(T, nr, nc):
    """connected components of the graph on rows and columns, edges = cells not in T"""
    seen, count = set(), 0
    for start in [("r", i) for i in range(nr)] + [("c", j) for j in range(nc)]:
        if start in seen:
            continue
        count += 1
        todo = [start]
        seen.add(start)
        while todo:
            kind, x = todo.pop()
            if kind == "r":
                nxt = [("c", j) for j in range(nc) if (x, j) not in T]
            else:
                nxt = [("r", i) for i in range(nr) if (i, x) not in T]
            for v in nxt:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
    return count


def check_extender(rep, name, tab, line, base, basename):
    """(X1), (X2) for one extender; returns {sign: row potential} and prints everything"""
    nr, nc = len(tab), len(tab[0])
    rep.say("-- 4. extender %s (%d x %d): %s" % (name, nr, nc, fmt(tab)))
    rep.eq("%s: sums of the rows (one per i)" % name, 87, [sum(r) for r in tab], [0] * nr)
    rep.eq("%s: sums of the columns" % name, 87, [sum(tab[i][j] for i in range(nr)) for j in range(nc)], [0] * nc)
    lo, hi = min(min(r) for r in tab), max(max(r) for r in tab)
    rep.rel("%s: smallest entry" % name, 87, lo, ">=", -1)
    rep.rel("%s: largest entry" % name, 87, hi, "<=", 1)
    out = {}
    rep.say("   %s = %s" % (basename, fmt(base)))
    for t in (1, -1):
        T = set((i, j) for i in range(nr) for j in range(nc) if tab[i][j] == t)
        rep.say("   T^{%+d}(%s) = %s" % (t, name, fmt(T)))
        offc = [(i, j) for i in range(nr) for j in range(nc) if (i, j) not in T]
        rows = []
        for i, j in offc:
            r = [0] * (nr + nc)
            r[i], r[nr + j] = 1, 1
            rows.append(r)
        ker, _ = kernel(rows, nr + nc)
        rep.eq("T^{%+d}(%s) independent: potentials (rho, gamma) with rho_i + gamma_j = 0 off T form the line (c, -c): dimension"
               % (t, name), 69, len(ker), 1)
        rep.eq("T^{%+d}(%s): number of components of the graph of the cells not in T" % (t, name), 69,
               components(T, nr, nc), 1)
        sol, _ = solve([r + [base[i][j]] for r, (i, j) in zip(rows, offc)]
                       + [[1] + [0] * (nr + nc - 1) + [0]], nr + nc)
        if not rep.eq("(X2) potentials for %s off T^{%+d}(%s), first row potential 0, exist"
                      % (basename, t, name), 88, sol is not None, True):
            raise Stop("no potentials: the corner condition cannot be computed")
        ro, co = sol[:nr], sol[nr:]
        rep.say("   row potentials %s, column potentials %s" % (fmt(ro), fmt(co)))
        rep.eq("(X2) %s(i, .) on the cells off T, and the sums of potentials" % basename, 88,
               [Fraction(base[i][j]) for i, j in offc], [ro[i] + co[j] for i, j in offc])
        rep.eq("the potentials are integral: largest denominator", 99, max(x.denominator for x in sol), 1)
        diff = [[base[i][j] - ro[i] - co[j] for j in range(nc)] for i in range(nr)]
        rep.say("   new slice of a'' (%s minus potentials): %s" % (basename, fmt(diff)))
        rep.eq("cells off T where it is not 0 (so T^{%+d}(%s) carries the class)" % (t, name), 101,
               [x for x in offc if diff[x[0]][x[1]] != 0], [])
        out[t] = ro
    return out


def check_xx(rep, c):
    n1, n2, n3 = c["n"]
    A, z = c["Atab"], c["z"]
    rep.say("-- 4. the data of Lemma XX")
    rep.eq("sizes of the second and third axis", c["t_line"], (n2, n3), c["t_axes"])
    rep.eq("shape of W", c["t_line"], (len(c["W"]), len(c["W"][0])), c["t_Wshape"])
    rep.eq("shape of V", c["t_line"], (len(c["V"]), len(c["V"][0])), c["t_Vshape"])
    rep.eq("z of Appendix A, and z of the text", c["t_line"], z, c["t_z"])
    third = [l for l in range(n3) if any(A[i][j][l] for i in range(n1) for j in range(n2))]
    second = [j for j in range(n2) if any(A[i][j][l] for i in range(n1) for l in range(n3))]
    rep.say("   slices met by a: third axis %s, second axis %s" % (fmt(third), fmt(second)))
    rep.eq("number of slices of the third and second axis met by a", c["t_line"], (len(third), len(second)),
           c["t_slices"])
    sl3 = [congruent2([[A[i][j][l] - A[i][j][0] for j in range(n2)] for i in range(n1)]) for l in range(n3)]
    rep.eq("mixed differences of a(.,.,l) - a(.,.,0): all slices of the third axis in one class", 67,
           sl3, [[0] * ((n1 - 1) * (n2 - 1))] * n3)
    sl2 = [congruent2([[A[i][j][l] - A[i][0][l] for l in range(n3)] for i in range(n1)]) for j in range(n2)]
    rep.eq("mixed differences of a(.,j,.) - a(.,0,.): all slices of the second axis in one class", 67,
           sl2, [[0] * ((n1 - 1) * (n3 - 1))] * n2)
    Bc = [[A[i][j][0] for j in range(n2)] for i in range(n1)]
    Bb = [[A[i][0][l] for l in range(n3)] for i in range(n1)]
    k3, k2 = congruent2(Bc), congruent2(Bb)
    rep.rel("slice class of the third axis is not 0: mixed differences of a(.,.,0)", 67, k3, "!=", [0] * len(k3))
    rep.rel("slice class of the second axis is not 0: mixed differences of a(.,0,.)", 67, k2, "!=", [0] * len(k2))
    R = check_extender(rep, "W", c["W"], c["W_line"], Bc, "B_c")
    E = check_extender(rep, "V", c["V"], c["V_line"], Bb, "B_b")
    rep.say("-- 4. (X3): z = " + fmt(z))
    rep.eq("sum of z", 89, sum(z, Fraction(0)), Fraction(0))
    rep.rel("smallest entry of z", 89, min(z), ">=", Fraction(-1))
    rep.rel("largest entry of z", 89, max(z), "<=", Fraction(1))
    for s in (1, -1):
        for t in (1, -1):
            D = [A[i][0][0] - R[t][i] - E[s][i] for i in range(n1)]
            I = [i for i in range(n1) if s * t * z[i] != 1]
            rep.say("   (s,t) = (%+d,%+d): D = %s, set {i : s t z_i != 1} = %s" % (s, t, fmt(D), fmt(I)))
            rep.rel("(s,t) = (%+d,%+d): that set is nonempty, its size" % (s, t), 89, len(I), ">", 0)
            if not I:
                continue
            vals = sorted(set(D[i] for i in I))
            rep.eq("(s,t) = (%+d,%+d): number of values of D on that set (constant)" % (s, t), 89, len(vals), 1)
            delta = D[I[0]]
            rep.say("   delta = " + fmt(delta))
            rep.eq("(s,t) = (%+d,%+d): corner values D - delta" % (s, t), c["t_line"],
                   [x - delta for x in D], c["corner"][(s, t)])


LOAD = [("facet", load_facet), ("B", load_B), ("face", load_face)]


def do_row(rep, c):
    check_points(rep, c)
    if c["kind"] == "facet":
        check_functional_facet(rep, c)
    else:
        check_functional_box(rep, c)
    check_tight(rep, c)
    check_relation(rep, c)
    check_lattice(rep, c)
    if c["kind"] == "B":
        check_xx(rep, c)


def sha(path):
    with open(path, "rb") as f:
        data = f.read()
    return hashlib.sha256(data).hexdigest(), data


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    print("check2.py sha256: " + sha(__file__)[0])
    try:
        ds, raw = sha(argv[1])
        text = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print("PARSE ERROR: cannot read the data file: %s" % e)
        return 2
    print("data file sha256: " + ds)
    print("Python: " + sys.version.replace("\n", " "))
    try:
        P = Paper(text, path=argv[1])
    except ParseError as e:
        print("PARSE ERROR: %s" % e)
        return 2
    loaded = []
    for kind, fn in LOAD:
        try:
            loaded.append((kind, fn(P), None))
        except ParseError as e:
            loaded.append((kind, None, str(e)))
    want = argv[2:] or [k for k, _ in LOAD]
    chosen = []
    unknown = []
    for w in want:
        hit = [t for t in loaded if t[0] == w or (t[1] is not None and w.isdigit() and t[1]["m"] == int(w))]
        if not hit:
            unknown.append(w)
        for t in hit:
            if t not in chosen:
                chosen.append(t)
    print("rows to do: " + ", ".join("%s (m = %s)" % (k, c["m"] if c else "not parsed") for k, c, _ in chosen))
    parse_bad = False
    for w in unknown:
        print("PARSE ERROR: no row %r (or its claims could not be parsed)" % w)
        parse_bad = True
    results, diff = [], False
    for kind, c, err in chosen:
        print()
        print("=" * 70)
        if err is not None:
            print("ROW %s: NOT CHECKED, its claims cannot be parsed: %s" % (kind, err))
            results.append((kind, None, "NOT CHECKED"))
            parse_bad = True
            continue
        print("ROW %s: m = %d, record of Appendix A at line %d, table row at line %d, |S| = %d, h = %d (paper)"
              % (kind, c["m"], c["head"], c["row"]["line"], c["row"]["S"], c["row"]["h"]))
        rep = Report()
        status = None
        try:
            do_row(rep, c)
        except ParseError as e:
            print("ROW %s: NOT CHECKED to the end, parse error: %s" % (kind, e))
            status, parse_bad = "NOT CHECKED (parse error)", True
        except Stop as e:
            print("ROW %s: STOPPED, the remaining claims are not checked: %s" % (kind, e))
            status, diff = "DIFFERENCE, stopped early", True
        except Exception:
            traceback.print_exc(file=sys.stdout)
            print("ROW %s: NOT CHECKED to the end, the program failed" % kind)
            status, parse_bad = "NOT CHECKED (program error)", True
        if rep.bad:
            diff = True
        results.append((kind, rep, status or ("all equal" if not rep.bad else "DIFFERENCE")))
    print()
    print("=" * 70)
    print("SUMMARY")
    for kind, rep, status in results:
        if rep is None:
            print("%s: %s" % (kind, status))
            continue
        print("%s: %d comparisons, %d not equal: %s" % (kind, rep.n, rep.bad, status))
        for b in rep.badlist:
            print("    not equal: " + b)
    print("cited and not computed in every row: Phi_m irreducible, every root a vertex, lattice points of C_m "
          "are the roots and 0 (H1)")
    code = 2 if parse_bad else (1 if diff else 0)
    print("exit code %d" % code)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
