"""automata.py: all the code from Chapters 1-16, in book order.

Run it with:  python3 automata.py
It prints every result shown in the book, chapter by chapter.
To stop at a chapter, delete everything after that chapter's last
section below.
"""


# ============================================================
# Chapter 1: Languages as Sets
# ============================================================

# ----------------------------------------
# 1.1 Alphabets and Strings

# automata.py: all the code in this book goes in
# this file, appended chapter by chapter
import itertools


def strings(sigma, n):
    """All strings of length <= n, shortest first."""
    chars = sorted(sigma)
    out = []
    for k in range(n + 1):
        for t in itertools.product(chars, repeat=k):
            out.append("".join(t))
    return out


print(strings({"a", "b"}, 2))


# ----------------------------------------
# 1.2 A Language Is a Set of Strings

def even_a(w):
    """L1: an even number of a's."""
    return w.count("a") % 2 == 0


def anbn(w):
    """L2: n a's followed by n b's."""
    n = len(w) // 2
    return w == "a" * n + "b" * n


def show(lang, sigma, n):
    """List the strings of length <= n in lang."""
    ws = [w for w in strings(sigma, n) if lang(w)]
    print([w if w else "ε" for w in ws])


show(even_a, {"a", "b"}, 3)
show(anbn, {"a", "b"}, 6)


# ----------------------------------------
# 1.3 Operations on Languages

def concat(A, B):
    """Concatenation AB."""
    return {x + y for x in A for y in B}


def star(A, n):
    """The part of A* with length at most n."""
    out, new = {""}, {""}
    while new:
        new = {w for w in concat(new, A)
               if len(w) <= n}
        new -= out
        out |= new
    return out


A, B = {"a", "ab"}, {"b", ""}
print(sorted(concat(A, B)))
print(sorted(star({"ab", "c"}, 3),
             key=lambda w: (len(w), w)))


# ============================================================
# Chapter 2: Making Languages with Grammars
# ============================================================

# ----------------------------------------
# 2.1 Rewriting Rules

# ----------------------------------------
# 2.2 Running Grammars in Python

from collections import deque


def is_terminal(form):
    """Does it contain no nonterminals (uppercase)?"""
    return not any(c.isupper() for c in form)


def generate(rules, start, n, slack=2, limit=200000):
    """Strings of length <= n the grammar makes."""
    seen, found = {start}, set()
    queue = deque([start])
    while queue and limit > 0:
        limit -= 1
        form = queue.popleft()
        if is_terminal(form):
            found.add(form)
            continue
        for lhs, rhs in rules:
            i = form.find(lhs)
            while i >= 0:
                new = form[:i] + rhs
                new += form[i + len(lhs):]
                t = sum(not c.isupper() for c in new)
                if (t <= n and len(new) <= n + slack
                        and new not in seen):
                    seen.add(new)
                    queue.append(new)
                i = form.find(lhs, i + 1)
    return sorted(found, key=lambda w: (len(w), w))


G_anbn = [("S", "aSb"), ("S", "")]
print(generate(G_anbn, "S", 8))


# ----------------------------------------
# 2.3 A Variety of Grammars

G_even = [("S", "aA"), ("S", "bS"), ("S", ""),
          ("A", "aS"), ("A", "bA")]
print(generate(G_even, "S", 3))


G_expr = [("E", "E+T"), ("E", "T"),
          ("T", "T*F"), ("T", "F"),
          ("F", "(E)"), ("F", "n")]
print(generate(G_expr, "E", 3))


G_abc = [("S", "aSBC"), ("S", "aBC"),
         ("CB", "BC"),
         ("aB", "ab"), ("bB", "bb"),
         ("bC", "bc"), ("cC", "cc")]
print(generate(G_abc, "S", 9))


# ----------------------------------------
# 2.4 Four Levels by the Shape of the Rules

def is_nt(c):
    return c.isupper()


def chomsky_type(rules, start="S"):
    """The grammar's type (3, 2, 1, 0)."""
    for l, _ in rules:
        if not any(is_nt(c) for c in l):
            raise ValueError(f"not a rule: {l!r}")
    rights = "".join(r for _, r in rules)

    def type3(l, r):
        if len(l) != 1 or not is_nt(l):
            return False
        if r == "" or (len(r) == 1 and not is_nt(r)):
            return True
        return (len(r) == 2 and not is_nt(r[0])
                and is_nt(r[1]))

    def type2(l, r):
        return len(l) == 1 and is_nt(l)

    def type1(l, r):
        if l == start and r == "":
            return start not in rights
        return len(l) <= len(r)

    for t, ok in [(3, type3), (2, type2), (1, type1)]:
        if all(ok(l, r) for l, r in rules):
            return t
    return 0


for name, G in [("G_even", G_even),
                ("G_anbn", G_anbn),
                ("G_expr", G_expr), ("G_abc", G_abc)]:
    print(name, "type", chomsky_type(G))


# ============================================================
# Chapter 3: Finite Automata
# ============================================================

# ----------------------------------------
# 3.1 A Machine That Decides Multiples of 3

# ----------------------------------------
# 3.2 The Definition of a DFA

# ----------------------------------------
# 3.3 Writing a DFA in Python

class DFA:
    def __init__(self, delta, start, accept):
        self.delta = delta    # {(state, char): next}
        self.start = start
        self.accept = set(accept)

    def run(self, w):
        """The state after w (None if stuck)."""
        q = self.start
        for c in w:
            q = self.delta.get((q, c))
            if q is None:
                return None
        return q

    def accepts(self, w):
        return self.run(w) in self.accept

    def states(self):
        qs = {self.start} | self.accept
        for (q, _), r in self.delta.items():
            qs |= {q, r}
        return qs

    def alphabet(self):
        return {c for (_, c) in self.delta}


mod3 = DFA({(r, c): (2 * r + int(c)) % 3
            for r in range(3) for c in "01"},
           start=0, accept={0})

for w in ["110", "111", "1001", "1111", "10010"]:
    print(w, int(w, 2), mod3.accepts(w))


# ----------------------------------------
# 3.4 A State Is a Summary of the Past

def trace(dfa, w):
    q, path = dfa.start, [str(dfa.start)]
    for c in w:
        q = dfa.delta.get((q, c))
        path.append(f"-{c}-> {q}")
    return " ".join(path)

print(trace(mod3, "10010"))


even_a_dfa = DFA(
    {("q0", "a"): "q1", ("q0", "b"): "q0",
     ("q1", "a"): "q0", ("q1", "b"): "q1"},
    start="q0", accept={"q0"})

# Compare with even_a from Chapter 1, up to length 8
ws = strings({"a", "b"}, 8)
same = all(even_a_dfa.accepts(w) == even_a(w)
           for w in ws)
print("compared", len(ws), "strings:", same)


# ----------------------------------------
# 3.5 Running Two Machines Side by Side

def product(A, B, both=True):
    """A DFA that runs A and B at once
    (the union if both=False)."""
    sigma = A.alphabet() | B.alphabet()
    start = (A.start, B.start)
    delta, todo, seen = {}, [start], {start}
    while todo:
        p, q = todo.pop()
        for c in sigma:
            nxt = (A.delta.get((p, c)),
                   B.delta.get((q, c)))
            delta[((p, q), c)] = nxt
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)

    def ok(p, q):
        x, y = p in A.accept, q in B.accept
        return (x and y) if both else (x or y)

    acc = {s for s in seen if ok(*s)}
    return DFA(delta, start, acc)


even_1 = DFA({("e", "0"): "e", ("e", "1"): "o",
              ("o", "0"): "o", ("o", "1"): "e"},
             start="e", accept={"e"})

both = product(mod3, even_1)
print("states:", len(both.states()))
print(*[w for w in strings({"0", "1"}, 5)
        if both.accepts(w) and w[:1] == "1"])


DEAD = "∅"

def complete(dfa, sigma):
    """Send every missing pair to the dead state ∅."""
    delta = dict(dfa.delta)
    for q in dfa.states() | {DEAD}:
        for c in sigma:
            delta.setdefault((q, c), DEAD)
    return DFA(delta, dfa.start, dfa.accept)

def complement(dfa, sigma):
    full = complete(dfa, sigma)
    return DFA(full.delta, full.start,
               full.states() - full.accept)

not3 = complement(mod3, "01")
print(*[w for w in strings("01", 4)
        if not3.accepts(w) and w[:1] == "1"])


# ============================================================
# Chapter 4: Nondeterminism and How to Remove It
# ============================================================

# ----------------------------------------
# 4.1 Machines That Don't Fix a Single Destination

# ----------------------------------------
# 4.2 Following Every Path at Once

class NFA:
    def __init__(self, delta, start, accept):
        self.delta = delta  # {(state, char): states}
        self.start = start    # the char "" means ε
        self.accept = set(accept)

    def close(self, S):
        """Add the states reachable by ε alone."""
        stack, out = list(S), set(S)
        while stack:
            q = stack.pop()
            for r in self.delta.get((q, ""), ()):
                if r not in out:
                    out.add(r)
                    stack.append(r)
        return frozenset(out)

    def step(self, S, c):
        """The states reachable from S on c."""
        nxt = set()
        for q in S:
            nxt |= self.delta.get((q, c), set())
        return self.close(nxt)

    def accepts(self, w):
        S = self.close({self.start})
        for c in w:
            S = self.step(S, c)
        return bool(S & self.accept)

    def alphabet(self):
        return {c for (_, c) in self.delta if c != ""}


def kth_last_a(k):
    """NFA: the k-th character from the end is a."""
    d = {(0, "a"): {0, 1}, (0, "b"): {0}}
    for i in range(1, k):
        d[(i, "a")] = {i + 1}
        d[(i, "b")] = {i + 1}
    return NFA(d, 0, {k})


N3 = kth_last_a(3)
for w in ["abb", "baab", "aaaa", "abab", "ab"]:
    print(w, N3.accepts(w))


S = N3.close({N3.start})
print(sorted(S))
for c in "baab":
    S = N3.step(S, c)
    print(c, sorted(S))


# ----------------------------------------
# 4.3 The Subset Construction: Turning an NFA into a DFA

def to_dfa(nfa):
    """Subset construction: a set becomes a state."""
    sigma = sorted(nfa.alphabet())
    start = nfa.close({nfa.start})
    delta, todo, seen = {}, [start], {start}
    while todo:
        S = todo.pop()
        for c in sigma:
            T = nfa.step(S, c)
            if not T:          # the empty set is dead
                continue
            delta[(S, c)] = T
            if T not in seen:
                seen.add(T)
                todo.append(T)
    acc = {S for S in seen if S & nfa.accept}
    return DFA(delta, start, acc)


def renumber(dfa):
    """Renumber states in breadth-first order."""
    sigma = sorted(dfa.alphabet())
    num, order = {dfa.start: 0}, [dfa.start]
    for q in order:
        for c in sigma:
            r = dfa.delta.get((q, c))
            if r is not None and r not in num:
                num[r] = len(order)
                order.append(r)
    delta = {(num[q], c): num[r]
             for (q, c), r in dfa.delta.items()
             if q in num}
    return DFA(delta, 0, {num[q] for q in dfa.accept
                          if q in num})


D3 = to_dfa(N3)
for S in sorted(D3.states(), key=sorted):
    mark = "accept" if S in D3.accept else ""
    print(f"{sorted(S)} {mark}".rstrip())


D3n = renumber(D3)
ws = strings({"a", "b"}, 10)
same = all(D3n.accepts(w) == N3.accepts(w)
           for w in ws)
print("compared", len(ws), "strings:", same)
print("DFA states:", len(D3n.states()))


# ----------------------------------------
# 4.4 The Price: An Explosion of States

for k in range(1, 9):
    d = to_dfa(kth_last_a(k))
    n = len(d.states())
    print(f"k={k}  NFA {k + 1:2} states  "
          f"DFA {n:3} states")


# ----------------------------------------
# 4.5 From Regular Grammars to NFAs

def grammar_to_nfa(rules, start="S"):
    """Read a regular (type 3) grammar as an NFA."""
    end = ("end",)   # never a grammar symbol
    d, acc = {}, {end}
    for lhs, rhs in rules:
        if rhs == "":
            acc.add(lhs)
        elif len(rhs) == 1:
            d.setdefault((lhs, rhs), set()).add(end)
        else:
            key = (lhs, rhs[0])
            d.setdefault(key, set()).add(rhs[1])
    return NFA(d, start, acc)


G_ab = [("S", "aS"), ("S", "bS"), ("S", "aA"),
        ("A", "b")]       # strings ending in ab
N_ab = grammar_to_nfa(G_ab)
print([w for w in strings("ab", 3)
       if N_ab.accepts(w)])
print(generate(G_ab, "S", 3))


# ============================================================
# Chapter 5: Regular Expressions and Automata Are the Same Thing
# ============================================================

# ----------------------------------------
# 5.1 The Definition of Regular Expressions

# ----------------------------------------
# 5.2 Turning a Regular Expression into a Tree

class Parser:
    """Turn a regex string into a tree (tuples)."""

    def __init__(self, src):
        self.s, self.i = src, 0

    def peek(self):
        if self.i < len(self.s):
            return self.s[self.i]
        return None

    def eat(self, c):
        if self.peek() != c:
            msg = f"expected {c} at position {self.i}"
            raise SyntaxError(msg)
        self.i += 1

    def parse(self):
        t = self.alt()
        if self.peek() is not None:
            msg = f"unexpected input at {self.i}"
            raise SyntaxError(msg)
        return t


class Parser(Parser):     # continued: paste below

    def alt(self):                  # r|s
        t = self.cat()
        while self.peek() == "|":
            self.eat("|")
            t = ("alt", t, self.cat())
        return t

    def cat(self):                  # rs
        parts = []
        while self.peek() not in (None, "|", ")"):
            parts.append(self.rep())
        if not parts:
            return ("eps",)
        t = parts[0]
        for p in parts[1:]:
            t = ("cat", t, p)
        return t


class Parser(Parser):     # continued: paste below

    def rep(self):                  # r*  r+  r?
        t = self.atom()
        while self.peek() in ("*", "+", "?"):
            op = self.peek()
            self.eat(op)
            if op == "*":
                t = ("star", t)
            elif op == "+":
                t = ("plus", t)
            else:
                t = ("alt", t, ("eps",))
        return t

    def atom(self):                 # a  (r)
        c = self.peek()
        if c == "(":
            self.eat("(")
            t = self.alt()
            self.eat(")")
            return t
        if c is None or c in "*+?":
            msg = f"expected a character at {self.i}"
            raise SyntaxError(msg)
        self.eat(c)
        return ("lit", c)


print(Parser("ab*").parse())
print(Parser("(a|)b").parse())


# ----------------------------------------
# 5.3 From Regular Expressions to NFAs: Thompson's Construction

def thompson(tree):
    """Build an NFA from a regex tree (Thompson)."""
    d = {}
    ids = itertools.count()

    def edge(p, c, q):
        d.setdefault((p, c), set()).add(q)

    def build(t):
        """NFA fragment for t: (entry, exit)."""
        s, f, kind = next(ids), next(ids), t[0]
        if kind == "lit":
            edge(s, t[1], f)
        elif kind == "eps":
            edge(s, "", f)
        elif kind == "cat":
            s1, f1 = build(t[1])
            s2, f2 = build(t[2])
            edge(s, "", s1)
            edge(f1, "", s2)
            edge(f2, "", f)
        elif kind == "alt":
            for sub in t[1:]:
                s1, f1 = build(sub)
                edge(s, "", s1)
                edge(f1, "", f)
        elif kind == "star":
            s1, f1 = build(t[1])
            for p in (s, f1):
                for q in (s1, f):
                    edge(p, "", q)
        elif kind == "plus":     # star without s -> f
            s1, f1 = build(t[1])
            edge(s, "", s1)
            edge(f1, "", s1)
            edge(f1, "", f)
        return s, f

    s, f = build(tree)
    return NFA(d, s, {f})


def regex_nfa(src):
    return thompson(Parser(src).parse())


import re


def same_as_re(src, sigma="ab", n=8):
    nfa = regex_nfa(src)
    return all(
        bool(re.fullmatch(src, w)) == nfa.accepts(w)
        for w in strings(sigma, n))


for src in ["(a|b)*abb", "a*b*", "(ab|ba)*",
            "(a|)b+", "((a|b)(a|b))*", "(a*b*)*",
            "b*(ab*ab*)*"]:
    print(f"{src:15}", same_as_re(src))


# ----------------------------------------
# 5.4 From DFAs to Regular Expressions: State Elimination

def top_alt(r):
    """Is there a | outside all parentheses?"""
    depth = 0
    for c in r:
        depth += {"(": 1, ")": -1}.get(c, 0)
        if c == "|" and depth == 0:
            return True
    return False


def atomic(r):
    """Is r one character, or wrapped in one ()?"""
    if len(r) == 1:
        return True
    if not (r.startswith("(") and r.endswith(")")):
        return False
    depth = 0
    for i, c in enumerate(r):
        depth += {"(": 1, ")": -1}.get(c, 0)
        if depth == 0 and i < len(r) - 1:
            return False
    return True


def re_alt(r, s):
    return r if r == s else f"{r}|{s}"


def re_cat(*parts):
    out = ""
    for r in parts:
        out += f"({r})" if top_alt(r) else r
    return out


def re_star(r):
    if r == "":
        return ""
    return r + "*" if atomic(r) else f"({r})*"


def to_regex(dfa, order=None):
    """State elimination: DFA to equivalent regex."""
    E = {}                      # {(p, q): regex}

    def add(p, q, r):
        if (p, q) in E:
            r = re_alt(E[(p, q)], r)
        E[(p, q)] = r

    for (p, c), q in dfa.delta.items():
        add(p, q, c)
    S, F = ("start",), ("final",)   # new names
    add(S, dfa.start, "")
    for q in dfa.accept:
        add(q, F, "")
    for k in order or sorted(dfa.states(), key=str):
        loop = re_star(E.pop((k, k), ""))
        ins = [(p, r) for (p, q), r in E.items()
               if q == k]
        outs = [(q, r) for (p, q), r in E.items()
                if p == k]
        for p, _ in ins:
            del E[(p, k)]
        for q, _ in outs:
            del E[(k, q)]
        for p, r1 in ins:
            for q, r3 in outs:
                add(p, q, re_cat(r1, loop, r3))
    return E.get((S, F))    # None: empty language


r3 = to_regex(mod3, order=[2, 1, 0])
print(r3)
print(all(bool(re.fullmatch(r3, w)) == mod3.accepts(w)
          for w in strings("01", 12)))


# ============================================================
# Chapter 6: Building a Regular Expression Engine
# ============================================================

# ----------------------------------------
# 6.1 More Notation

class Parser2(Parser):
    """A Parser that also reads ., [...], and \\."""
    def atom(self):
        c = self.peek()
        if c == ".":
            self.eat(".")
            return ("any",)
        if c == "[":
            return self.char_set()
        if c == "\\":
            self.eat("\\")
            c = self.one()
            return ("lit", c)
        return super().atom()

    def char_set(self):
        self.eat("[")
        neg = self.peek() == "^"
        if neg:
            self.eat("^")
        chars = set()
        while self.peek() not in ("]", None):
            lo = self.one()
            if self.peek() == "-":
                self.eat("-")
                hi = self.one()
                for k in range(ord(lo), ord(hi) + 1):
                    chars.add(chr(k))
            else:
                chars.add(lo)
        self.eat("]")
        return ("set", frozenset(chars), neg)

    def one(self):
        c = self.peek()
        if c is None:
            msg = f"expected a character at {self.i}"
            raise SyntaxError(msg)
        self.i += 1
        return c


# ----------------------------------------
# 6.2 Turning a Regular Expression into a List of Instructions

def compile_re(tree):
    """A regex tree to a list of instructions."""
    prog = []

    def emit(*ins):
        prog.append(list(ins))
        return len(prog) - 1

    def gen(t):
        k = t[0]
        if k == "lit":
            emit("char", t[1])
        elif k in ("any", "set"):
            emit(*t)
        elif k == "cat":
            gen(t[1])
            gen(t[2])
        elif k == "alt":
            sp = emit("split", None, None)
            prog[sp][1] = len(prog)
            gen(t[1])
            j = emit("jmp", None)
            prog[sp][2] = len(prog)
            gen(t[2])
            prog[j][1] = len(prog)
        elif k == "star":
            sp = emit("split", None, None)
            prog[sp][1] = len(prog)
            gen(t[1])
            emit("jmp", sp)
            prog[sp][2] = len(prog)
        elif k == "plus":
            top = len(prog)
            gen(t[1])
            sp = emit("split", top, None)
            prog[sp][2] = len(prog)

    gen(tree)
    emit("match")
    return prog


def listing(prog):
    for i, ins in enumerate(prog):
        print(f"{i:2}  {' '.join(map(str, ins))}")


listing(compile_re(Parser2("a(b|c)*d").parse()))


def char_ok(ins, c):
    op = ins[0]
    if op == "char":
        return c == ins[1]
    if op == "any":
        return True
    if op == "set":
        return (c in ins[1]) != ins[2]
    return False


# ----------------------------------------
# 6.3 Trying One Path at a Time: Backtracking

def backtrack(prog, w):
    """Try branches one by one. (matched?, steps)"""
    steps = 0

    def run(pc, i):
        nonlocal steps
        while True:
            steps += 1
            ins = prog[pc]
            op = ins[0]
            if op == "match":
                return i == len(w)
            if op == "jmp":
                pc = ins[1]
            elif op == "split":
                if run(ins[1], i):
                    return True
                pc = ins[2]
            elif i < len(w) and char_ok(ins, w[i]):
                pc, i = pc + 1, i + 1
            else:
                return False

    return run(0, 0), steps


# ----------------------------------------
# 6.4 Following Every Path at Once: Thompson's Simulation

def simulate(prog, w):
    """Advance every live path at the same time."""
    steps = 0

    def add(S, pc, seen):
        """From pc, follow jmp and split; add to S."""
        if pc in seen:
            return
        seen.add(pc)
        ins = prog[pc]
        if ins[0] == "jmp":
            add(S, ins[1], seen)
        elif ins[0] == "split":
            add(S, ins[1], seen)
            add(S, ins[2], seen)
        else:
            S.append(pc)

    S = []
    add(S, 0, set())
    for c in w:
        T, seen = [], set()
        for pc in S:
            steps += 1
            if char_ok(prog[pc], c):
                add(T, pc + 1, seen)
        S = T
    hit = any(prog[pc][0] == "match" for pc in S)
    return hit, steps     # (matched?, steps)


# ----------------------------------------
# 6.5 Comparing the Two Engines

prog = compile_re(Parser2("(a+)+b").parse())
print(" n      backtrack  all paths")
for n in [4, 8, 12, 16]:
    w = "a" * n
    _, b = backtrack(prog, w)
    _, s = simulate(prog, w)
    print(f"{n:2} {b:14,} {s:10,}")


import time

for n in [16, 18, 20, 22]:
    t = time.perf_counter()
    re.fullmatch("(a+)+b", "a" * n)
    ms = (time.perf_counter() - t) * 1000
    print(f"n={n}  {ms:8.1f} ms")


# ----------------------------------------
# 6.6 Finished: A Small Regular Expression Engine

class Regex:
    """A small ReDoS-free regex engine."""

    def __init__(self, src):
        tree = Parser2(src).parse()
        dots = ("star", ("any",))
        around = ("cat", dots, ("cat", tree, dots))
        self.full = compile_re(tree)
        self.anywhere = compile_re(around)

    def fullmatch(self, w):
        return simulate(self.full, w)[0]

    def search(self, w):
        return simulate(self.anywhere, w)[0]


import random

rng = random.Random(2026)
tests = ["[a-c]+x", "a.c", "(ab|cd)*e?", "[^ab]+",
         "x(a|b)*y", "\\.[a-z]+", "c[ab]?c"]
chars = "abcdex.y"
ok = 0
for src in tests:
    mine = Regex(src)
    for _ in range(2000):
        n = rng.randint(0, 8)
        w = "".join(rng.choice(chars)
                    for _ in range(n))
        ok += (mine.fullmatch(w)
               == bool(re.fullmatch(src, w)))
        ok += (mine.search(w)
               == bool(re.search(src, w)))
print(f"{ok:,} / {len(tests) * 4000:,}")


print(Regex("(a+)+b").fullmatch("a" * 100_000))


# ----------------------------------------
# 6.7 So Why Backtracking?

# ----------------------------------------
# 6.8 Preventing ReDoS in Practice

import time


def timed(pat, w, f=re.search):
    """Time (ms) for re function f on pat, w."""
    t = time.perf_counter()
    f(pat, w)
    return (time.perf_counter() - t) * 1000


pat = r"\s+$"
for n in [5000, 10000, 20000]:
    w = "x" + " " * n + "x"
    print(f"n={n:5}  {timed(pat, w):7.1f} ms")


import sys

if sys.version_info >= (3, 11):     # new in 3.11
    w = "a" * 24
    for pat in ["(a+)+b", "(?>a+)+b", "(a++)+b"]:
        t = timed(pat, w, re.fullmatch)
        print(f"{pat:9} {t:9.3f} ms")


# ============================================================
# Chapter 7: The Smallest Machine
# ============================================================

# ----------------------------------------
# 7.1 Wasted States

D = renumber(to_dfa(regex_nfa("(a|b)*abb")))
print("states:", len(D.states()))
for (q, c), r in sorted(D.delta.items()):
    print(f"{q} -{c}-> {r}")
print("accept:", sorted(D.accept))


# ----------------------------------------
# 7.2 Distinguishable States

def minimize(dfa):
    """Moore's method: the DFA with fewest states."""
    sigma = sorted(dfa.alphabet())
    full = complete(dfa, sigma)
    qs = full.states()
    group = {q: int(q in full.accept) for q in qs}
    while True:
        tag = {q: (group[q],)
               + tuple(group[full.delta[(q, c)]]
                       for c in sigma)
               for q in qs}
        kinds = sorted(set(tag.values()))
        names = {t: i for i, t in enumerate(kinds)}
        new = {q: names[tag[q]] for q in qs}
        if len(names) == len(set(group.values())):
            break
        group = new
    delta = {(group[q], c): group[full.delta[(q, c)]]
             for q in qs for c in sigma}
    acc = {group[q] for q in full.accept}
    # Drop the dead group; go back to "no destination"
    dead = {g for g in set(group.values())
            if g not in acc
            and all(delta[(g, c)] == g
                    for c in sigma)}
    delta = {k: v for k, v in delta.items()
             if k[0] not in dead and v not in dead}
    start = group[full.start]
    return renumber(DFA(delta, start, acc))


M = minimize(D)
print("states:", len(M.states()))
for (q, c), r in sorted(M.delta.items()):
    print(f"{q} -{c}-> {r}")
print("accept:", sorted(M.accept))


def sizes(src):
    nfa = regex_nfa(src)
    dfa = to_dfa(nfa)
    mini = minimize(dfa)
    states = {q for (q, _) in nfa.delta}
    for S in nfa.delta.values():
        states |= S
    return (len(states), len(dfa.states()),
            len(mini.states()))


print(f"{'regex':17}  NFA  DFA   min")
for src in ["(a|b)*abb", "(a*b*)*", "(ab|ba)*",
            "(a|b)*a(a|b)(a|b)", "(aa|aaa)*"]:
    n, d, m = sizes(src)
    print(f"{src:17} {n:4} {d:4} {m:5}")


# ----------------------------------------
# 7.3 The Myhill–Nerode Theorem

# ----------------------------------------
# 7.4 Deciding Whether Two Regular Expressions Are the Same

def difference(A, B):
    """The shortest string where A and B disagree."""
    sigma = sorted(A.alphabet() | B.alphabet())
    start = (A.start, B.start)
    seen = {start: ""}
    queue = deque([start])
    while queue:
        p, q = queue.popleft()
        if (p in A.accept) != (q in B.accept):
            return seen[(p, q)]
        for c in sigma:
            nxt = (A.delta.get((p, c)),
                   B.delta.get((q, c)))
            if nxt not in seen:
                seen[nxt] = seen[(p, q)] + c
                queue.append(nxt)
    return None                 # they never disagree


def compare(r, s):
    A = to_dfa(regex_nfa(r))
    B = to_dfa(regex_nfa(s))
    w = difference(A, B)
    if w is None:
        print(f"{r} = {s}")
    else:
        print(f"{r} ≠ {s}  e.g. {w or 'ε'}")


compare("(a|b)*", "(a*b*)*")
compare("(ab)*a", "a(ba)*")
compare("(a|b)*abb", "(a|b)*bb")
compare("a*b*", "(a|b)*")
compare("(aa|aaa)*", "(|aa+)")


# ============================================================
# Chapter 8: Languages That Are Not Regular
# ============================================================

# ----------------------------------------
# 8.1 A Long Input Always Passes Through a Loop

def pump(dfa, w):
    """Split w as x, y, z where a state repeats."""
    q, seen = dfa.start, {dfa.start: 0}
    for i, c in enumerate(w, 1):
        q = dfa.delta.get((q, c))
        if q in seen:
            j = seen[q]
            return w[:j], w[j:i], w[i:]
        seen[q] = i
    return None             # no state repeated


x, y, z = pump(mod3, "10010")
print(f"x={x!r} y={y!r} z={z!r}")
for i in range(4):
    v = x + y * i + z
    print(i, v, int(v, 2), mod3.accepts(v))


# ----------------------------------------
# 8.2 The Pumping Lemma

# ----------------------------------------
# 8.3 $a^n b^n$ Is Not Regular

def every_split_fails(w, p, lang):
    """For every split with |xy|<=p, |y|>=1, does
    x y^i z fall out of lang for some i?"""
    count = 0
    for j in range(p + 1):
        for k in range(j + 1, p + 1):
            x, y, z = w[:j], w[j:k], w[k:]
            count += 1
            vs = [x + y * i + z for i in range(4)]
            if all(lang(v) for v in vs):
                return False, count
    return True, count


for p in range(1, 9):
    w = "a" * p + "b" * p
    ok, n = every_split_fails(w, p, anbn)
    print(f"p={p}  splits {n:2}  all fail: {ok}")


# ----------------------------------------
# 8.4 A Machine That Finds Counterexamples

def refute(dfa, lang, make):
    """A string proving dfa does not accept lang."""
    w = make(len(dfa.states()))
    if dfa.accepts(w) != lang(w):
        return w
    x, y, z = pump(dfa, w)
    for i in (0, 2):
        v = x + y * i + z
        if dfa.accepts(v) != lang(v):
            return v
    return None             # no luck for this lang


def make_anbn(k):
    return "a" * k + "b" * k


for src in ["(|ab|aabb|aaabbb)", "a*b*", "(ab)*",
            "(|a(|a(|ab)b)b)"]:
    D = minimize(to_dfa(regex_nfa(src)))
    w = refute(D, anbn, make_anbn)
    print(f"{src:17} {w:14} {D.accepts(w)!s:5}"
          f" {anbn(w)}")


# ----------------------------------------
# 8.5 Matching Parentheses and HTML

# ----------------------------------------
# 8.6 "Regular Expressions" That Write Non-Regular Languages

back = re.compile(r"(a*)b\1")
print([w for w in strings("ab", 7)
       if back.fullmatch(w)])


tag = re.compile(r"<(\w+)>(.*?)</\1>")
for s in ["<b>bold</b>", "<b>bold</i>",
          "<b><i>italic</i></b>"]:
    m = tag.fullmatch(s)
    print(s, "→", m.group(2) if m else None)


# ============================================================
# Chapter 9: Context-Free Grammars and Parse Trees
# ============================================================

# ----------------------------------------
# 9.1 Grammars That Make Nesting

# Uses: generate from Chapter 2
G_paren = [("S", "SS"), ("S", "(S)"), ("S", "()")]
print(*generate(G_paren, "S", 6))


# ----------------------------------------
# 9.2 Parse Trees

# Uses: is_nt from Chapter 2
from functools import cache

def parse_trees(rules, start, w):
    """All parse trees of w (no ε-rules)."""

    @cache
    def sym(X, i, j):   # trees: X makes w[i:j]
        if not is_nt(X):
            return [X] if w[i:j] == X else []
        out = []
        for lhs, rhs in rules:
            if lhs == X:
                for kids in seq(rhs, i, j):
                    out.append((X, kids))
        return out

    @cache
    def seq(rhs, i, j): # the sequence rhs: w[i:j]
        if rhs == "":
            return [()] if i == j else []
        out = []
        for k in range(i + 1, j - len(rhs) + 2):
            for t in sym(rhs[0], i, k):
                for rest in seq(rhs[1:], k, j):
                    out.append((t,) + rest)
        return out

    return sym(start, 0, len(w))


def show_tree(t, depth=0):
    """Draw a parse tree with indentation."""
    if isinstance(t, str):
        print("  " * depth + t)
        return
    X, kids = t
    print("  " * depth + X)
    for k in kids:
        show_tree(k, depth + 1)

for t in parse_trees(G_paren, "S", "(())"):
    show_tree(t)


# ----------------------------------------
# 9.3 Derivations and Parse Trees

def leftmost(t):
    """The leftmost derivation from a parse tree."""
    form, steps = [t], []
    while True:
        steps.append("".join(
            x if isinstance(x, str) else x[0]
            for x in form))
        for k, x in enumerate(form):
            if not isinstance(x, str):
                form[k:k + 1] = list(x[1])
                break
        else:
            return steps

# Uses: G_expr from Chapter 2
t, = parse_trees(G_expr, "E", "n+n*n")
print(" ⇒ ".join(leftmost(t)[:5]))
print("⇒", " ⇒ ".join(leftmost(t)[5:]))


# ----------------------------------------
# 9.4 Ambiguous Grammars

DIGITS = "0123456789"
G_amb = [("E", "E+E"), ("E", "E-E"), ("E", "E*E"),
         ("E", "(E)")] + [("E", d) for d in DIGITS]
print(len(parse_trees(G_amb, "E", "2+3*4")))


def evaluate(t):
    """The value of the expression in a tree."""
    if isinstance(t, str):
        return int(t)
    X, kids = t
    if len(kids) == 1:
        return evaluate(kids[0])
    if kids[0] == "(":
        return evaluate(kids[1])
    a, op, b = kids
    x, y = evaluate(a), evaluate(b)
    return {"+": x + y, "-": x - y, "*": x * y}[op]

def grouped(t):
    """A string with each operation wrapped in [ ]."""
    if isinstance(t, str):
        return t
    X, kids = t
    s = "".join(grouped(k) for k in kids)
    sub = [k for k in kids if not isinstance(k, str)]
    if len(kids) > 1 and sub and kids[0] != "(":
        return f"[{s}]"
    return s

for w in ["2+3*4", "8-4-2"]:
    for t in parse_trees(G_amb, "E", w):
        print(w, grouped(t), "=", evaluate(t))


for n in range(1, 8):
    w = "+".join("1" * n)
    print(n, len(parse_trees(G_amb, "E", w)))


def ambiguous(rules, start, n):
    """Strings of length <= n with 2+ trees."""
    return [w for w in generate(rules, start, n)
            if len(parse_trees(rules, start, w)) > 1]

print(ambiguous(G_paren, "S", 6))


# ----------------------------------------
# 9.5 Writing Precedence and Associativity into the Grammar

def calc(digits):
    """The calculator grammar over digits."""
    return [("E", "E+T"), ("E", "E-T"), ("E", "T"),
            ("T", "T*F"), ("T", "F"),
            ("F", "(E)")] + [("F", d) for d in digits]

G_calc = calc(DIGITS)
exprs = ["2+3*4", "8-4-2", "(8-4)-2",
         "8-(4-2)", "2*(3+4)"]
for w in exprs:
    ts = parse_trees(G_calc, "E", w)
    v = evaluate(ts[0])
    print(f"{w:8} trees {len(ts)}  value {v}")


for name, G in [("G_amb", G_amb), ("G_calc", G_calc)]:
    small = [r for r in G
             if r[1] not in DIGITS or r[1] == "1"]
    ws = generate(small, "E", 7)
    amb = ambiguous(small, "E", 7)
    n, m = len(ws), len(amb)
    print(f"{name:6} exprs {n}  ambiguous {m}")


# ----------------------------------------
# 9.6 The Dangling Else

G_if = [("S", "iS"), ("S", "iSeS"), ("S", "a")]
for t in parse_trees(G_if, "S", "iiaea"):
    print(grouped(t))


# ============================================================
# Chapter 10: Pushdown Automata
# ============================================================

# ----------------------------------------
# 10.1 Counting Parentheses with a Stack

PAIR = {")": "(", "]": "[", "}": "{"}


def balanced(w):
    """Do the brackets match? (with a stack)"""
    stack = []
    for c in w:
        if c in "([{":
            stack.append(c)
        elif not stack or stack.pop() != PAIR[c]:
            return False
    return not stack


for w in ["([]{()})", "([)]", "(()", "{[]}()"]:
    print(f"{w:9} {balanced(w)}")


# ----------------------------------------
# 10.2 The Definition of a PDA

# ----------------------------------------
# 10.3 Writing a PDA in Python

from collections import deque


class PDA:
    """A pushdown automaton."""

    def __init__(self, delta, start, accept):
        # {(state, char, pop): {(next state, push)}}
        self.delta = delta
        self.start = start
        self.accept = set(accept)

    def moves(self, q, c, st):
        """Moves on c, in state q with stack st."""
        for X in {"", st[:1]}:
            for r, push in self.delta.get(
                    (q, c, X), ()):
                yield r, push + st[len(X):]


# Override: extend PDA above with run
class PDA(PDA):
    def run(self, w):
        """Configurations to acceptance, or None."""
        first = (self.start, 0, "")
        back = {first: None}
        queue = deque([first])
        while queue:
            conf = queue.popleft()
            q, i, st = conf
            if i == len(w) and q in self.accept:
                path = []
                while conf:
                    path.append(conf)
                    conf = back[conf]
                return path[::-1]
            nexts = [(r, i, s) for r, s
                     in self.moves(q, "", st)]
            if i < len(w):
                nexts += [(r, i + 1, s) for r, s
                          in self.moves(q, w[i], st)]
            for nxt in nexts:
                r, j, s = nxt
                if len(s) > len(w) - j + 2:
                    continue        # a hopeless path
                if nxt not in back:
                    back[nxt] = conf
                    queue.append(nxt)
        return None

    def accepts(self, w):
        return self.run(w) is not None


def show_run(pda, w):
    """Print the configurations up to acceptance."""
    path = pda.run(w)
    if path is None:
        print("not accepted")
        return
    for q, i, st in path:
        read, rest = w[:i] or "ε", st or "ε"
        print(f"{q}  read {read:7} stack {rest}")


P_anbn = PDA({
    ("q0", "", ""): {("q1", "$")},
    ("q1", "a", ""): {("q1", "A")},
    ("q1", "b", "A"): {("q2", "")},
    ("q2", "b", "A"): {("q2", "")},
    ("q1", "", "$"): {("q3", "")},
    ("q2", "", "$"): {("q3", "")},
}, "q0", {"q3"})
show_run(P_anbn, "aaabbb")


# Uses: strings and anbn from Chapter 1
ws = strings({"a", "b"}, 10)
same = all(P_anbn.accepts(w) == anbn(w) for w in ws)
print("compared", len(ws), "strings:", same)


# ----------------------------------------
# 10.4 A PDA for Brackets

OPEN, CLOSE = "([{", ")]}"
d = {("q0", "", ""): {("q1", "$")},
     ("q1", "", "$"): {("q2", "")}}
for o, c in zip(OPEN, CLOSE):
    d[("q1", o, "")] = {("q1", o)}
    d[("q1", c, o)] = {("q1", "")}
P_br = PDA(d, "q0", {"q2"})

for w in ["([]{()})", "([)]", "(()", "{[]}()"]:
    print(f"{w:9} {P_br.accepts(w)}")


# ----------------------------------------
# 10.5 Guessing the Middle: Nondeterminism

d = {("q0", "", ""): {("q1", "$")},
     ("q1", "", ""): {("q2", "")},  # bet: the middle
     ("q2", "", "$"): {("q3", "")}}
for c in "ab":
    d[("q1", c, "")] = {("q1", c)}  # first half: push
    d[("q2", c, c)] = {("q2", "")}  # second: compare
P_pal = PDA(d, "q0", {"q3"})


def even_pal(w):
    return len(w) % 2 == 0 and w == w[::-1]


same = all(P_pal.accepts(w) == even_pal(w)
           for w in ws)
print("compared", len(ws), "strings:", same)
show_run(P_pal, "abba")


# ----------------------------------------
# 10.6 Building a PDA from a Grammar

# Uses: is_nt from Chapter 2
def grammar_to_pda(rules, start):
    """A PDA accepting the grammar's language."""
    d = {("p", "", ""): {("q", start + "$")},
         ("q", "", "$"): {("f", "")}}
    for lhs, rhs in rules:
        key = ("q", "", lhs)
        d.setdefault(key, set()).add(("q", rhs))
    for _, rhs in rules:
        for c in rhs:
            if not is_nt(c):
                d[("q", c, c)] = {("q", "")}
    return PDA(d, "p", {"f"})


# Uses: G_calc from Chapter 9
P_calc = grammar_to_pda(G_calc, "E")
show_run(P_calc, "1+2")


for G, S, sigma, n in [(G_paren, "S", "()", 10),
                       (calc("1"), "E", "1+-*()", 6)]:
    P = grammar_to_pda(G, S)
    made = set(generate(G, S, n))
    ws = strings(set(sigma), n)
    same = all(P.accepts(w) == (w in made)
               for w in ws)
    print(f"compared {len(ws)} (grammar makes "
          f"{len(made)}): {same}")


# ----------------------------------------
# 10.7 From PDAs to Grammars, and Determinism

# Uses: OPEN, CLOSE, P_br (10.4), strings (Ch. 1)
d = {("q1", "", "$"): {("q0", "")}}
for o, c in zip(OPEN, CLOSE):
    d[("q0", o, "")] = {("q1", o + "$")}
    for x in OPEN:      # pop top x, push it back
        d[("q1", o, x)] = {("q1", o + x)}
    d[("q1", c, o)] = {("q1", "")}
P_br_det = PDA(d, "q0", {"q0"})

ws = strings(set("()[]"), 8)
print(all(P_br_det.accepts(w) == P_br.accepts(w)
          for w in ws))


# ============================================================
# Chapter 11: Building Parsers
# ============================================================

# ----------------------------------------
# 11.1 Copying a Grammar into Functions: Recursive Descent

class Calc:
    """Evaluate an expression by recursive descent."""

    def __init__(self, src):
        self.s, self.i = src.replace(" ", ""), 0

    def peek(self):
        if self.i < len(self.s):
            return self.s[self.i]
        return None

    def eat(self, c):
        if self.peek() != c:
            msg = f"expected {c} at {self.i}"
            raise SyntaxError(msg)
        self.i += 1

    def parse(self):
        v = self.expr()
        if self.peek() is not None:
            msg = f"unexpected input at {self.i}"
            raise SyntaxError(msg)
        return v


class Calc(Calc):     # continued: paste below

    def expr(self):             # E → T (('+'|'-') T)*
        v = self.term()
        while self.peek() in ("+", "-"):
            op = self.peek()
            self.eat(op)
            t = self.term()
            v = v + t if op == "+" else v - t
        return v

    def term(self):             # T → F ('*' F)*
        v = self.factor()
        while self.peek() == "*":
            self.eat("*")
            v *= self.factor()
        return v

    def factor(self):           # F → '(' E ')' | num
        if self.peek() == "(":
            self.eat("(")
            v = self.expr()
            self.eat(")")
            return v
        j = self.i
        while (self.i < len(self.s)
               and self.s[self.i].isdigit()):
            self.i += 1
        if j == self.i:
            msg = f"expected a number at {self.i}"
            raise SyntaxError(msg)
        return int(self.s[j:self.i])


for src in ["2+3*4", "8-4-2", "2*(3+4)", "12*(30-4)",
            "2+*3"]:
    try:
        print(src, "=", Calc(src).parse())
    except SyntaxError as e:
        print(src, "→", e)


# ----------------------------------------
# 11.2 Reading JSON

import re

NUM = re.compile(r"-?(0|[1-9][0-9]*)(\.[0-9]+)?"
                 r"([eE][+-]?[0-9]+)?")
ESC = {'"': '"', "\\": "\\", "/": "/", "b": "\b",
       "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
HEX4 = re.compile(r"[0-9a-fA-F]{4}")


def pair_up(t):
    """Join one character written as two \\u escapes
    (a surrogate pair)."""
    return t.encode("utf-16", "surrogatepass").decode(
        "utf-16", "surrogatepass")


class JSONReader:
    """Read JSON into Python values (rec. descent)."""

    def __init__(self, src):
        self.s, self.i = src, 0

    def peek(self):
        """Skip whitespace; peek at the next char."""
        while (self.i < len(self.s)
               and self.s[self.i] in " \t\n\r"):
            self.i += 1
        if self.i < len(self.s):
            return self.s[self.i]
        return None

    def error(self, msg):
        """Add the line and column (from 1)."""
        line = self.s.count("\n", 0, self.i) + 1
        col = self.i - self.s.rfind("\n", 0, self.i)
        where = f"line {line}, col {col}"
        return SyntaxError(f"{where}: {msg}")

    def eat(self, c):
        if self.peek() != c:
            raise self.error(f"expected {c}")
        self.i += 1

    def parse(self):
        v = self.value()
        if self.peek() is not None:
            raise self.error("extra characters")
        return v


# Override: extend JSONReader above with the body
class JSONReader(JSONReader):
    def value(self):
        c = self.peek()
        if c == "{":
            return self.obj()
        if c == "[":
            return self.arr()
        if c == '"':
            return self.string()
        words = [("true", True), ("false", False),
                 ("null", None)]
        for word, v in words:
            if self.s.startswith(word, self.i):
                self.i += len(word)
                return v
        return self.number()

    def obj(self):              # { "key": value, …}
        self.eat("{")
        out = {}
        if self.peek() == "}":
            self.eat("}")
            return out
        while True:
            k = self.string()
            self.eat(":")
            out[k] = self.value()
            if self.peek() == "}":
                self.eat("}")
                return out
            self.eat(",")


# Override: extend JSONReader with arr
class JSONReader(JSONReader):
    def arr(self):              # [ value, ... ]
        self.eat("[")
        out = []
        if self.peek() == "]":
            self.eat("]")
            return out
        while True:
            out.append(self.value())
            if self.peek() == "]":
                self.eat("]")
                return out
            self.eat(",")


# Override: extend JSONReader with strings and numbers
class JSONReader(JSONReader):
    def string(self):           # "…" (reads é too)
        self.eat('"')
        out = []
        while self.i < len(self.s):
            c = self.s[self.i]
            self.i += 1
            if c == '"':
                return pair_up("".join(out))
            if c < " ":
                self.i -= 1
                raise self.error("raw control char")
            if c != "\\":
                out.append(c)
                continue
            e = self.s[self.i:self.i + 1]
            self.i += 1
            if e == "u":
                out.append(self.hex4())
            elif e in ESC:
                out.append(ESC[e])
            else:
                self.i -= 1
                raise self.error("bad escape \\")
        raise self.error("unclosed string")


# Override: extend JSONReader with hex4, number
class JSONReader(JSONReader):
    def hex4(self):             # 4 hex digits
        h = self.s[self.i:self.i + 4]
        if not HEX4.fullmatch(h):
            raise self.error("\\u needs 4 hex digits")
        self.i += 4
        return chr(int(h, 16))

    def number(self):           # -12.5e3 and so on
        m = NUM.match(self.s, self.i)
        if not m:
            raise self.error("expected a value")
        self.i = m.end()
        t = m.group()
        if any(c in t for c in ".eE"):
            return float(t)
        return int(t)


src = '''{"name": "automata",
 "pages": [1, 2.5, -3e2], "ok": true,
 "memo": null, "esc": "a\\n\\u00e9"}'''
for k, v in JSONReader(src).parse().items():
    print(f"{k:5} {v!r}")


import json
import random


def random_value(rng, depth=0):
    """A random JSON value (as a Python value)."""
    kinds = ["int", "float", "str", "bool", "null"]
    if depth < 3:
        kinds += ["list", "dict"]
    k = rng.choice(kinds)
    if k == "int":
        return rng.randint(-1000, 1000)
    if k == "float":
        return rng.uniform(-1e6, 1e6)
    if k == "str":
        n = rng.randint(0, 5)
        chars = 'ab"\\\n é\U0001F600'
        return "".join(rng.choice(chars)
                       for _ in range(n))
    if k == "bool":
        return rng.random() < 0.5
    if k == "null":
        return None
    n = rng.randint(0, 3)
    if k == "list":
        return [random_value(rng, depth + 1)
                for _ in range(n)]
    return {f"k{j}": random_value(rng, depth + 1)
            for j in range(n)}


# Uses: random_value above
rng = random.Random(1)
ok = 0
for _ in range(1000):
    v = random_value(rng)
    asc = rng.random() < 0.5
    text = json.dumps(v, ensure_ascii=asc,
                      indent=rng.choice([None, 2]))
    ok += JSONReader(text).parse() == json.loads(text)
print(ok, "/ 1000")

bads = ['[1, 2', '{"a" 1}', '[1,]', '"abc',
        '"\\u12"', '[1,\n 2,,]', '"a\nb"']
for bad in bads:
    try:
        JSONReader(bad).parse()
        print(repr(bad), "was accepted")
    except SyntaxError as e:
        print(f"{bad!r:13} → {e}")


# ----------------------------------------
# 11.3 Reading Any Grammar: Chomsky Normal Form

# Uses: is_nt from Chapter 2
import itertools
import string


def nullable(R):
    """Nonterminals that can make ε."""
    null = set()
    while True:
        new = {l for l, r in R
               if all(c in null for c in r)}
        if new <= null:
            return null
        null |= new


def remove_eps(R, null):
    """Step 1: keep or drop each nullable symbol."""
    R2 = set()
    for l, r in R:
        opts = [(c, "") if c in null else (c,)
                for c in r]
        for p in itertools.product(*opts):
            if "".join(p):
                R2.add((l, "".join(p)))
    return R2


# Uses: is_nt from Chapter 2
def is_unit(r):
    return len(r) == 1 and is_nt(r)


def remove_units(R):
    """Step 2: replace A → B by B's other rules."""
    def reach(A):
        seen, todo = {A}, [A]
        while todo:
            X = todo.pop()
            for l, r in R:
                if l == X and is_unit(r) \
                        and r not in seen:
                    seen.add(r)
                    todo.append(r)
        return seen

    return {(A, r) for A in {l for l, _ in R}
            for B in reach(A)
            for l, r in R
            if l == B and not is_unit(r)}


# Uses: is_nt from Chapter 2
def name_terminals(R, fresh):
    """Step 3: terminals in long right sides → X_a."""
    name, R4 = {}, set()
    for l, r in sorted(R):
        if len(r) >= 2:
            for c in r:
                if not is_nt(c) and c not in name:
                    name[c] = next(fresh)
                    R4.add((name[c], c))
            r = "".join(name.get(c, c) for c in r)
        R4.add((l, r))
    return R4


def split_pairs(R, fresh):
    """Step 4: split A → BCD into A → BY, Y → CD."""
    pair, R5 = {}, set()
    for l, r in sorted(R):
        while len(r) > 2:
            if r[1:] not in pair:
                pair[r[1:]] = next(fresh)
            R5.add((l, r[0] + pair[r[1:]]))
            l, r = pair[r[1:]], r[1:]
        R5.add((l, r))
    return R5


# Uses: the four step functions above
def to_cnf(rules, start):
    """Chomsky normal form. Returns (rules, start)."""
    used = {c for l, r in rules for c in l + r}
    used.add(start)
    fresh = (c for c in string.ascii_uppercase
             + "ΓΔΘΛΞΠΣΦΨΩ" if c not in used)
    S0 = next(fresh)
    R = {(S0, start)} | set(rules)
    null = nullable(R)
    R = remove_units(remove_eps(R, null))
    R = split_pairs(name_terminals(R, fresh), fresh)
    if S0 in null:
        R.add((S0, ""))
    return sorted(R), S0


# Uses: G_anbn from Chapter 2
R, S = to_cnf(G_anbn, "S")
print("start symbol:", S)
for l, r in R:
    print(f"  {l} → {r or 'ε'}")


P_cnf = grammar_to_pda(R, S)
print([w for w in strings("ab", 4)
       if P_cnf.accepts(w)])


# ----------------------------------------
# 11.4 Filling in a Table: The CYK Algorithm

def cyk(rules, start, w):
    """Can a grammar in CNF make w?"""
    n = len(w)
    if n == 0:
        return (start, "") in rules
    T = {}      # T[i, j] = symbols making w[i:j]
    for i, c in enumerate(w):
        T[i, i + 1] = {l for l, r in rules if r == c}
    for size in range(2, n + 1):
        for i in range(n - size + 1):
            j = i + size
            T[i, j] = set()
            for l, r in rules:
                if len(r) != 2:
                    continue
                B, C = r
                for k in range(i + 1, j):
                    if B in T[i, k] and C in T[k, j]:
                        T[i, j].add(l)
    return start in T[0, n]


tests = [(G_anbn, "S", "ab", 10),
         (G_paren, "S", "()", 10),
         (calc("1"), "E", "1+-*()", 6)]
for G, S0, sigma, n in tests:
    R, S = to_cnf(G, S0)
    made = set(generate(G, S0, n))
    ws = strings(set(sigma), n)
    same = all(cyk(R, S, w) == (w in made)
               for w in ws)
    k = len(R)
    print(f"rules {k:2}  compared {len(ws)}: {same}")


# ============================================================
# Chapter 12: Languages That Are Not Context-Free
# ============================================================

# ----------------------------------------
# 12.1 Repetition Inside a Parse Tree

def spans(t, i=0):
    """(symbol, start, end) for each subtree."""
    if isinstance(t, str):
        return [], i + 1
    out, j = [], i
    for k in t[1]:
        sub, j = spans(k, j)
        out += sub
    return out + [(t[0], i, j)], j


def split5(t, w):
    """Split w in 5 where a symbol repeats below."""
    nodes, _ = spans(t)
    best = None
    for X, i, j in nodes:
        for Y, k, l in nodes:
            inside = (i <= k and l <= j
                      and (i, j) != (k, l))
            if X != Y or not inside:
                continue
            key = (k == i or l == j, j - i)
            if best is None or key < best[0]:
                best = (key, i, j, k, l)
    _, i, j, k, l = best
    return w[:i], w[i:k], w[k:l], w[l:j], w[j:]


# Uses: parse_trees and G_calc from Chapter 9
G_anbn1 = [("S", "aSb"), ("S", "ab")]
for G, S, w in [(G_anbn1, "S", "aaabbb"),
                (G_calc, "E", "2*(3+4)")]:
    t = parse_trees(G, S, w)[0]
    u, v, x, y, z = split5(t, w)
    print(f"u={u!r} v={v!r} x={x!r} y={y!r} z={z!r}")
    for i in range(4):
        s = u + v * i + x + y * i + z
        ok = len(parse_trees(G, S, s)) > 0
        print(" ", i, s, ok)


# ----------------------------------------
# 12.2 The Pumping Lemma for Context-Free Languages

# ----------------------------------------
# 12.3 $a^n b^n c^n$ Is Not Context-Free

def anbncn(w):
    n = len(w) // 3
    return w == "a" * n + "b" * n + "c" * n


def every_split_fails5(w, p, lang):
    """For every split with |vxy|<=p, |vy|>=1, does
    u v^i x y^i z fall out of lang for some i?"""
    count = 0
    for a in range(len(w) + 1):
        top = min(a + p, len(w))
        for b in range(a, top + 1):
            for c in range(b, top + 1):
                for d in range(c, top + 1):
                    if a == b and c == d:
                        continue    # v, y empty
                    u, v, x = w[:a], w[a:b], w[b:c]
                    y, z = w[c:d], w[d:]
                    count += 1
                    vs = [u + v * i + x + y * i + z
                          for i in range(4)]
                    if all(lang(s) for s in vs):
                        return False, count
    return True, count


for p in range(1, 7):
    w = "a" * p + "b" * p + "c" * p
    ok, n = every_split_fails5(w, p, anbncn)
    print(f"p={p}  splits {n:4}  all fail: {ok}")


# ----------------------------------------
# 12.4 "Declare Before Use"

def copy_lang(w):
    x, sep, y = w.partition("#")
    return sep == "#" and x == y


for p in range(1, 6):
    h = "a" * p + "b" * p
    w = h + "#" + h
    ok, n = every_split_fails5(w, p, copy_lang)
    print(f"p={p}  splits {n:3}  all fail: {ok}")


# ----------------------------------------
# 12.5 Not Closed Under Intersection

G1 = [("S", "Sc"), ("S", "A"),
      ("A", "aAb"), ("A", "")]      # a^n b^n c^m
G2 = [("S", "aS"), ("S", "B"),
      ("B", "bBc"), ("B", "")]      # a^m b^n c^n
L1 = set(generate(G1, "S", 9))
L2 = set(generate(G2, "S", 9))
both = sorted(L1 & L2, key=len)
print(len(L1), len(L2), [w or "ε" for w in both])


# ============================================================
# Chapter 13: Context-Sensitive Grammars and Linear Bounded Automata
# ============================================================

# ----------------------------------------
# 13.1 Context-Sensitive Grammars Again

# Uses: G_abc from Chapter 2
for l, r in G_abc:
    print(f"{l:2} → {r}")


def cs_member(rules, start, w):
    """Can a noncontracting grammar make w?"""
    if w == "":
        return (start, "") in rules
    seen, todo = {start}, [start]
    while todo:
        form = todo.pop()
        if form == w:
            return True
        for lhs, rhs in rules:
            i = form.find(lhs)
            while i >= 0:
                j = i + len(lhs)
                new = form[:i] + rhs + form[j:]
                short = len(new) <= len(w)
                if short and new not in seen:
                    seen.add(new)
                    todo.append(new)
                i = form.find(lhs, i + 1)
    return False


# Uses: anbncn from Chapter 12
ws = strings({"a", "b", "c"}, 7)
same = all(cs_member(G_abc, "S", w)
           == (anbncn(w) and w != "") for w in ws)
print("compared", len(ws), "strings:", same)


# ----------------------------------------
# 13.2 Rewriting a Noncontracting Grammar as a Context-Sensitive Grammar

def is_cs_rule(l, r):
    """Is l → r of the form αAβ → αγβ (γ nonempty)?"""
    for i, A in enumerate(l):
        a, b = l[:i], l[i + 1:]
        if (is_nt(A) and r.startswith(a)
                and r.endswith(b)
                and len(r) > len(a) + len(b)):
            return True
    return False


print([(l, r) for l, r in G_abc
       if not is_cs_rule(l, r)])


# Uses: import string from Chapter 11
def to_csg(rules):
    """Rewrite a noncontracting grammar as a CSG."""
    used = {c for l, r in rules for c in l + r}
    fresh = (c for c in string.ascii_uppercase
             + "ΓΔΘΛΞΠΣΦΨΩ" if c not in used)
    # A terminal a on the left of a rule that doesn't
    # fit becomes X_a in every rule; add X_a → a
    bad = sorted({c for l, r in rules
                  if r and not is_cs_rule(l, r)
                  for c in l if not is_nt(c)})
    name = {c: next(fresh) for c in bad}
    out = [(name[c], c) for c in bad]
    for l, r in rules:
        l = "".join(name.get(c, c) for c in l)
        r = "".join(name.get(c, c) for c in r)
        if r == "" or is_cs_rule(l, r):
            out.append((l, r))
            continue
        Z = [next(fresh) for _ in l]
        m = len(l)
        for k in range(m):          # l[k] to Z_k
            a, b = "".join(Z[:k]), l[k + 1:]
            out.append((a + l[k] + b, a + Z[k] + b))
        for k in range(m):          # Z_k to r[k]
            a, b = r[:k], "".join(Z[k + 1:])
            new = r[k:] if k == m - 1 else r[k]
            out.append((a + Z[k] + b, a + new + b))
    return out


G_abc_cs = to_csg(G_abc)
for l, r in G_abc_cs:
    if (l, r) not in G_abc:
        print(f"{l:2} → {r}")
print(all(is_cs_rule(l, r) for l, r in G_abc_cs))
same = all(cs_member(G_abc_cs, "S", w)
           == cs_member(G_abc, "S", w) for w in ws)
print("same language:", same)


# ----------------------------------------
# 13.3 Linear Bounded Automata

class LBA:
    """A deterministic linear bounded automaton."""

    def __init__(self, delta, start, accept):
        # {(state, symbol): (next state, write, move)}
        self.delta = delta
        self.start = start
        self.accept = accept

    def run(self, w, show=False):
        """True if it accepts, False if it rejects."""
        tape = ["<"] + list(w) + [">"]
        q, h, seen = self.start, 1, set()
        while q != self.accept:
            conf = (q, h, "".join(tape))
            if conf in seen:
                return False    # seen before
            seen.add(conf)
            if show and q == self.start:
                print("".join(tape))
            key = (q, tape[h])
            if key not in self.delta:
                return False    # no move defined
            q, tape[h], move = self.delta[key]
            if tape[0] != "<" or tape[-1] != ">":
                return False    # rewrote a marker
            h += 1 if move == "R" else -1
            if not 0 <= h < len(tape):
                return False    # went past < or >
        return True


d = {}


def rule(q, syms, r, write, move):
    """The same move for every symbol in syms."""
    for s in syms:
        d[(q, s)] = (r, write or s, move)


rule("q0", "X", "q0", None, "R")    # skip marked a's
rule("q0", "a", "q1", "X", "R")     # mark an a
rule("q0", "Y", "q4", None, "R")    # no a left
rule("q0", ">", "acc", None, "L")   # empty input
rule("q1", "aY", "q1", None, "R")
rule("q1", "b", "q2", "Y", "R")     # mark a b
rule("q2", "bZ", "q2", None, "R")
rule("q2", "c", "q3", "Z", "L")     # mark a c
rule("q3", "abYZ", "q3", None, "L")
rule("q3", "X", "q0", None, "R")    # back at the left
rule("q4", "Y", "q4", None, "R")
rule("q4", "Z", "q5", None, "R")
rule("q5", "Z", "q5", None, "R")
rule("q5", ">", "acc", None, "L")   # all matched
M_abc = LBA(d, "q0", "acc")

print(M_abc.run("aabbcc", show=True))


ws = strings({"a", "b", "c"}, 9)
same = all(M_abc.run(w) == anbncn(w) for w in ws)
print("compared", len(ws), "strings:", same)


# ============================================================
# Chapter 14: Turing Machines
# ============================================================

# ----------------------------------------
# 14.1 Removing the Tape's Limit

# ----------------------------------------
# 14.2 Writing a Turing Machine in Python

class TM:
    """A deterministic TM (infinite tape)."""

    def __init__(self, delta, start, accept,
                 blank="_"):
        # {(state, sym): (next, write, "L"/"R")}
        self.delta = delta
        self.start = start
        self.accept = accept
        self.blank = blank

    def picture(self, tape, h=None):
        """The tape contents, with cell h in [ ]."""
        keys = [k for k, s in tape.items()
                if s != self.blank]
        if h is not None:
            keys.append(h)
        if not keys:
            return ""
        out = ""
        for k in range(min(keys), max(keys) + 1):
            s = tape.get(k, self.blank)
            out += f"[{s}]" if k == h else s
        return out


# Override: extend TM above with run
class TM(TM):
    def run(self, w, head=0, limit=100000,
            show=False):
        """Returns (answer, tape, steps). answer:
        True accept, False reject, None timed out."""
        tape = dict(enumerate(w))
        q, h = self.start, head
        for steps in range(limit + 1):
            if show:
                pic = self.picture(tape, h)
                print(f"{q:4} {pic}")
            if q == self.accept:
                return True, self.picture(tape), steps
            key = (q, tape.get(h, self.blank))
            if key not in self.delta:
                return (False, self.picture(tape),
                        steps)
            q, tape[h], move = self.delta[key]
            h += 1 if move == "R" else -1
        return None, self.picture(tape), limit


def table(rows):
    """Build a table of moves from rows of
    (state, symbols, next state, write, move)."""
    d = {}
    for q, syms, r, write, move in rows:
        for s in syms:
            d[(q, s)] = (r, write or s, move)
    return d


# ----------------------------------------
# 14.3 Adding 1 to a Binary Number

INC = TM(table([
    ("q0", "01", "q0", None, "R"),   # go right
    ("q0", "_", "q1", None, "L"),
    ("q1", "1", "q1", "0", "L"),     # carry
    ("q1", "0_", "ok", "1", "L"),    # write 1, done
]), "q0", "ok")

print(INC.run("1011", show=True))
for w in ["0", "111", "10011"]:
    print(w, INC.run(w))


# ----------------------------------------
# 14.4 Addition and Copying

ADD = TM(table([
    ("q0", "1", "q0", None, "R"),
    ("q0", "+", "q1", "1", "R"),     # + to 1
    ("q1", "1", "q1", None, "R"),
    ("q1", "_", "q2", None, "L"),
    ("q2", "1", "ok", "_", "L"),     # erase a 1
]), "q0", "ok")

for w in ["111+11", "1+1", "+", "1111+"]:
    print(f"{w:7}", ADD.run(w))


COPY = TM(table([
    ("s", "ab", "s", None, "R"),
    ("s", "_", "home", "#", "L"),     # # at right end
    ("home", "ab", "home", None, "L"),
    ("home", "_", "find", None, "R"),
    ("find", "AB", "find", None, "R"),
    ("find", "a", "ca", "A", "R"),    # mark an a
    ("find", "b", "cb", "B", "R"),    # mark a b
    ("find", "#", "fix", None, "L"),  # all copied
    ("ca", "ab#", "ca", None, "R"),
    ("ca", "_", "back", "a", "L"),    # write the a
    ("cb", "ab#", "cb", None, "R"),
    ("cb", "_", "back", "b", "L"),    # write the b
    ("back", "ab#", "back", None, "L"),
    ("back", "AB", "find", None, "R"),
    ("fix", "A", "fix", "a", "L"),    # unmark
    ("fix", "B", "fix", "b", "L"),
    ("fix", "_", "ok", None, "R"),
]), "s", "ok")

for w in ["", "a", "abb", "abab"]:
    print(f"{w or 'ε':5}", COPY.run(w))
for n in [4, 8, 16, 32]:
    print(f"a × {n:2}  steps {COPY.run('a' * n)[2]}")


# ----------------------------------------
# 14.5 $a^n b^n c^n$ Once More

# Uses: M_abc from Chapter 13, anbncn from Chapter 12
T_abc = TM(M_abc.delta, "q0", "acc")
print(T_abc.run("<aabbcc>", head=1))
ws = strings({"a", "b", "c"}, 7)
same = all(T_abc.run("<" + w + ">", head=1)[0]
           == anbncn(w) for w in ws)
print("compared", len(ws), "strings:", same)


# ----------------------------------------
# 14.6 Machines That Never Stop

LOOP = TM(table([
    ("q0", "_", "q0", None, "R"),
]), "q0", "ok")
print(LOOP.run("", limit=1000))


# ============================================================
# Chapter 15: Problems That Cannot Be Solved
# ============================================================

# ----------------------------------------
# 15.1 Turning Machines into Strings

def encode(tm):
    """Turn a Turing machine into one string."""
    rows = [f"{q},{ord(s)},{r},{ord(w)},{m}"
            for (q, s), (r, w, m)
            in sorted(tm.delta.items())]
    head = f"{tm.start},{tm.accept},{ord(tm.blank)}"
    return head + "|" + ";".join(rows)


def decode(code):
    """The inverse of encode: a TM from a string."""
    head, body = code.split("|")
    start, accept, blank = head.split(",")
    delta = {}
    for row in body.split(";") if body else []:
        q, s, r, w, m = row.split(",")
        delta[(q, chr(int(s)))] = (r, chr(int(w)), m)
    return TM(delta, start, accept, chr(int(blank)))


# Uses: INC from Chapter 14
code = encode(INC)
print(len(code), "characters")
print(code.replace(";", ";\n"))


# ----------------------------------------
# 15.2 The Universal Turing Machine

def utm(code, w, limit=100000):
    """Run the machine with code on input w."""
    return decode(code).run(w, limit=limit)


print(utm(encode(INC), "1011"))
print(utm(encode(COPY), "abb"))


# ----------------------------------------
# 15.3 The Halting Problem Is Undecidable

ALPHA = string.ascii_letters + string.digits + ",;|"
ANY = ALPHA + "_"
LOOP_ALL = TM(table([
    ("q0", ANY, "q0", None, "R"),
]), "q0", "ok")
HALT_ALL = TM({}, "ok", "ok")
EVEN = TM(table([
    ("e", ALPHA, "o", None, "R"),       # even so far
    ("o", ALPHA, "e", None, "R"),       # odd so far
    ("e", "_", "ok", None, "R"),
    ("o", "_", "spin", None, "R"),
    ("spin", "_", "spin", None, "R"),   # never stops
]), "e", "ok")
NO_L = ALPHA.replace("L", "")
HAS_L = TM(table([
    ("q0", NO_L, "q0", None, "R"),
    ("q0", "L", "ok", None, "R"),
    ("q0", "_", "spin", None, "R"),
    ("spin", "_", "spin", None, "R"),
]), "q0", "ok")

machines = [("INC", INC), ("LOOP_ALL", LOOP_ALL),
            ("HALT_ALL", HALT_ALL), ("EVEN", EVEN),
            ("HAS_L", HAS_L)]
codes = [encode(m) for _, m in machines]


def halts(tm, w):
    return tm.run(w, limit=20000)[0] is not None


for name, m in machines:
    row = ["halt" if halts(m, c) else "loop"
           for c in codes]
    print(f"{name:9}", " ".join(row))
diag = ["loop" if halts(m, encode(m)) else "halt"
        for _, m in machines]
print("D        ", " ".join(diag))


# ----------------------------------------
# 15.4 Recognizable but Not Decidable

# ----------------------------------------
# 15.5 How Many Steps Should We Wait?

def busy(spec):
    """A TM from a table like 'A0:1RB A1:1LB …'."""
    rows = []
    for item in spec.split():
        (q, s), (w, m, r) = item.split(":")
        rows.append((q, s, r, w, m))
    return TM(table(rows), "A", "H", blank="0")


BB2 = busy("A0:1RB A1:1LB B0:1LA B1:1RH")
BB4 = busy("A0:1RB A1:1LB B0:1LA B1:0LC "
           "C0:1RH C1:1LD D0:1RD D1:0RA")
for name, m in [("BB2", BB2), ("BB4", BB4)]:
    ok, tape, steps = m.run("")
    ones = tape.count("1")
    print(f"{name}: stops after {steps} steps, "
          f"{ones} ones")


# ============================================================
# Chapter 16: The Chomsky Hierarchy as a Whole
# ============================================================

# ----------------------------------------
# 16.1 The Four Steps Side by Side

# ----------------------------------------
# 16.2 Which Operations Are They Closed Under?

# ----------------------------------------
# 16.3 Which Questions Can Be Answered?

def productive(rules):
    """Nonterminals that make a terminal string."""
    good = set()
    while True:
        new = {l for l, r in rules
               if all(c in good or not is_nt(c)
                      for c in r)}
        if new <= good:
            return good
        good |= new


def cfg_empty(rules, start):
    """Does the grammar make no strings at all?"""
    return start not in productive(rules)


G_none = [("S", "aS"), ("S", "SB"), ("B", "b")]
for name, G, S in [("G_anbn", G_anbn, "S"),
                   ("G_calc", G_calc, "E"),
                   ("G_none", G_none, "S")]:
    good = sorted(productive(G))
    print(f"{name:6}", cfg_empty(G, S), good)
