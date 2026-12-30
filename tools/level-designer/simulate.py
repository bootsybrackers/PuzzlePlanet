#!/usr/bin/env python3
"""Estimate how hard Puzzle Planet levels are by letting a bot play each one many times.

    python3 tools/level-designer/simulate.py                 # every level, 10 runs each
    python3 tools/level-designer/simulate.py --levels 37-84 --runs 20
    python3 tools/level-designer/simulate.py --chapter 4 --streak 3
    python3 tools/level-designer/simulate.py --tune design/levels/specs/chapter_0{4,5,6,7}.json

The board is set up exactly as the game does it (BoardManager.cs): holes in the bottom-right,
the iced and free rows scrambled apart with 4 random slides per tile, locks put on board
positions after the scramble and opened once 4 tiles are in place, ice broken once every
other tile is in place.

The bot plays like a person who knows the usual method: one tile at a time, row by row,
the last two rows column by column, the final few tiles by search. Each tile takes the
shortest route that leaves the finished tiles alone. Three players differ in how often
they make a pointless move (a random slide) instead:

    skilled  0%    average 15%    casual 30%

Pass rate = share of runs finished within the level's moves, on no streak unless --streak
is given (2: +20 moves, 3: also one free swap). --tune sets moves from the first-try pass
rate with streaks included (see "Streaks and tuning"). Bought extra moves are left out. Use the numbers to compare levels with
each other and with chapters 1-3, whose difficulty you know from playing: the bot is a
stand-in for a player, not a measurement of real ones.
"""
import argparse
import heapq
import json
import os
import random
import statistics
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEVELS = os.path.join(ROOT, "Client", "Assets", "Resources", "Levels")
PROFILES = {"skilled": 0.0, "average": 0.15, "casual": 0.30}
STREAK_BONUS = 20          # BoardController.StreakBonusMoves
UNLOCK_AT = 4              # BoardManager.CheckAndUnlockTiles
ENDGAME = 5                # tiles left in a phase when the bot switches to search


# ── The game ─────────────────────────────────────────────────────────────────

class Game:
    """The board and its rules, as in BoardManager.cs. Cells are r*C+c; a tile's id is its home."""

    def __init__(self, conf, rng):
        self.R, self.C = conf["rows"], conf["columns"]
        R, C = self.R, self.C
        self.nb = [[n for n in ((r - 1) * C + c if r > 0 else None, (r + 1) * C + c if r < R - 1 else None,
                                r * C + c - 1 if c > 0 else None, r * C + c + 1 if c < C - 1 else None)
                    if n is not None] for r in range(R) for c in range(C)]
        ice_rows = set(conf.get("ice_rows") or [])
        iced = [r for r in range(R) if r in ice_rows]
        free = [r for r in range(R) if r not in ice_rows]
        for attempt in range(51):              # the game scrambles again if the locks trap the holes
            self.board = list(range(R * C))
            self._place_holes(conf["holes"], free, iced)
            if free:
                self._scramble(free, rng)
            if iced:
                self._scramble_iced(iced, rng)
            self.locked = set()
            for pos in conf.get("locked_tiles") or []:
                cell = pos["row"] * C + pos["column"]
                if self.board[cell] is None:  # a hole on the lock: pull in the first tile
                    src = next(i for i, t in enumerate(self.board) if t is not None)
                    self.board[cell], self.board[src] = self.board[src], None
                self.locked.add(self.board[cell])
            self.iced = {self.board[r * C + c] for r in iced for c in range(C)} - {None}
            if not self.stuck():
                break
        self.moves = 0

    def _place_holes(self, holes, free, iced):
        R, C, b = self.R, self.C, self.board
        for k in range(holes):
            b[R * C - 1 - k] = None
        if not free or not iced or any(b[r * C + c] is None for r in free for c in range(C)):
            return
        src = next(r * C + c for r in reversed(free) for c in reversed(range(C)) if b[r * C + c] is not None)
        dst = next(r * C + c for r in reversed(iced) for c in reversed(range(C)) if b[r * C + c] is None)
        b[dst], b[src] = b[src], None

    def _scramble(self, rows, rng):
        C, rowset = self.C, set(rows)
        cells = [r * C + c for r in rows for c in range(C)]
        steps = 4 * sum(self.board[i] is not None for i in cells)
        best, lowest = None, None
        for _ in range(15):
            saved = list(self.board)
            for _ in range(steps):
                options = [(n, h) for h in cells if self.board[h] is None
                           for n in self.nb[h] if n // C in rowset and self.board[n] is not None]
                if not options:
                    break
                n, h = rng.choice(options)
                self.board[h], self.board[n] = self.board[n], None
            correct = sum(self.board[i] == i for i in cells)
            if lowest is None or correct < lowest:
                lowest, best = correct, list(self.board)
            if correct < 2:
                return
            self.board = saved
        self.board = best

    def _scramble_iced(self, rows, rng):
        C, b = self.C, self.board
        cells = [r * C + c for r in rows for c in range(C)]
        if any(b[i] is None for i in cells):
            return self._scramble(rows, rng)
        temp = next(i for i in reversed(cells) if b[i] is not None)
        saved, b[temp] = b[temp], None
        self._scramble(rows, rng)
        hole = next((i for i in cells if self.board[i] is None), temp)
        self.board[hole] = saved

    # rules
    def movable(self, tile):
        return tile is not None and tile not in self.locked and tile not in self.iced

    def legal_moves(self):
        return [(n, h) for h, t in enumerate(self.board) if t is None
                for n in self.nb[h] if self.movable(self.board[n])]

    def move(self, src, dst):
        b = self.board
        b[dst], b[src] = b[src], None
        self.moves += 1
        self._check()

    def swap(self, a, b):
        """The free-swap booster: two tiles (or a tile and a hole) change places, no move used."""
        self.board[a], self.board[b] = self.board[b], self.board[a]
        self._check()

    def _check(self):
        b = self.board
        if self.locked and sum(t == i for i, t in enumerate(b)) >= UNLOCK_AT:
            self.locked = set()
        if self.iced and all(t == i for i, t in enumerate(b) if t is not None and t not in self.iced):
            self.iced = set()

    def stuck(self):
        """True when the locks can never open: the holes are walled in by locked tiles with too
        few tiles that could still reach their spots to make 4 correct."""
        if not self.locked:
            return False
        b, open_cells = self.board, {i for i, t in enumerate(self.board) if self.movable(t) or t is None}
        reach, todo = set(), [i for i, t in enumerate(b) if t is None]
        while todo:
            i = todo.pop()
            if i in reach:
                continue
            reach.add(i)
            todo += [n for n in self.nb[i] if n in open_cells and n not in reach]
        could = sum(1 for i in reach if b[i] is not None and b[i] in reach)
        fixed = sum(1 for i, t in enumerate(b) if t == i and i not in reach)
        return could + fixed < UNLOCK_AT

    def solved(self):
        return all(t is None or t == i for i, t in enumerate(self.board))


# ── The player ───────────────────────────────────────────────────────────────

def method_order(homes, C):
    """Rows top to bottom; the last two rows column by column."""
    rows = sorted({h // C for h in homes})
    head, tail = rows[:-2], rows[-2:]
    order = [h for r in head for h in sorted(x for x in homes if x // C == r)]
    for c in range(C):
        order += [r * C + c for r in tail if r * C + c in homes]
    return order


def route(game, walls, tiles):
    """Shortest slides that bring each of `tiles` home without touching `walls`. BFS over the
    tiles' positions and the holes (all other free tiles are interchangeable)."""
    b, nb = game.board, game.nb
    holes = tuple(i for i, t in enumerate(b) if t is None)
    start = (tuple(b.index(t) for t in tiles), holes)
    goal = tuple(tiles)
    parent = {start: None}
    queue = deque([start])
    limit = 400_000
    while queue:
        state = queue.popleft()
        pos, hs = state
        if pos == goal:
            path = []
            while parent[state] is not None:
                state, mv = parent[state]
                path.append(mv)
            return path[::-1]
        for h in hs:
            for n in nb[h]:
                if n in walls or n in hs:
                    continue
                npos = tuple(h if p == n else p for p in pos)
                nhs = tuple(sorted(n if x == h else x for x in hs))
                nxt = (npos, nhs)
                if nxt not in parent:
                    parent[nxt] = (state, (n, h))
                    if len(parent) > limit:
                        return None
                    queue.append(nxt)
    return None


def finish(game, walls):
    """A* over every cell that isn't a wall: brings all tiles there home."""
    C, nb = game.C, game.nb
    cells = [i for i in range(len(game.board)) if i not in walls]
    index = {c: k for k, c in enumerate(cells)}
    start = tuple(game.board[c] for c in cells)

    def h(state):
        return sum(abs(t // C - c // C) + abs(t % C - c % C) for t, c in zip(state, cells) if t is not None)

    tie = 0
    frontier = [(h(start), 0, tie, start)]
    parent = {start: None}
    while frontier:
        _, g, _, state = heapq.heappop(frontier)
        if h(state) == 0:
            path = []
            while parent[state] is not None:
                state, mv = parent[state]
                path.append(mv)
            return path[::-1]
        if len(parent) > 40_000:
            return None
        for k, t in enumerate(state):
            if t is not None:
                continue
            for n in nb[cells[k]]:
                j = index.get(n)
                if j is None or state[j] is None:
                    continue
                nxt = list(state)
                nxt[k], nxt[j] = state[j], None
                nxt = tuple(nxt)
                if nxt not in parent:
                    parent[nxt] = (state, (n, cells[k]))
                    tie += 1
                    heapq.heappush(frontier, (g + 1 + h(nxt), g + 1, tie, nxt))
    return None


class Player:
    def __init__(self, game, mistake_rate, rng):
        self.g, self.p, self.rng = game, mistake_rate, rng
        self.plan, self.kept, self.no_finish = [], [], None

    def make_plan(self):
        """The next few slides. The finished tiles are a correct run at the start of the method
        order; while a lock is shut, tiles beyond that run that are already right are kept too."""
        g = self.g
        b = g.board
        targets = {t for t in b if t is not None and (not g.iced or t not in g.iced)}
        order = method_order(targets, g.C)
        k = 0
        while k < len(order) and b[order[k]] == order[k]:
            k += 1
        done = set(order[:k])
        blocked = {i for i, t in enumerate(b) if t is not None and not g.movable(t)}
        if g.locked:
            return self.open_locks(blocked, done)
        self.kept = []
        remaining = [h for h in order if h not in done]
        if not remaining:
            return []
        if len(remaining) <= ENDGAME and not g.locked and self.no_finish != (g.moves // 25):
            for back in range(0, k + 1):       # search the tail; widen it if it is too cramped
                if len(remaining) + back > 9:
                    break
                path = finish(g, blocked | set(order[:k - back]))
                if path:
                    return path
            self.no_finish = g.moves // 25     # don't search again for a while
        h = remaining[0]
        walls = blocked | done
        path = route(g, walls, [h])
        if path is None and k:
            prev = order[k - 1]                # the last tile of a row: place it with the one before
            path = route(g, walls - {prev}, [prev, h])
        return path or []

    def open_locks(self, blocked, done):
        """While locks are shut: place the easiest tiles until 4 are right, keeping the ones
        placed so far; if they wall the holes in, give the last one up."""
        g, b = self.g, self.g.board
        self.kept = [h for h in self.kept if b[h] == h]
        while True:
            walls = blocked | done | set(self.kept)
            best = None
            for h in range(len(b)):
                if h in walls or b[h] == h or h not in b or not g.movable(h):
                    continue
                path = route(g, walls, [h])
                if path and (best is None or len(path) < len(best[1])):
                    best = (h, path)
            if best:
                self.kept.append(best[0])
                return best[1]
            if not self.kept:
                return []
            self.kept.pop()

    def random_move(self, last):
        options = [m for m in self.g.legal_moves() if last is None or m != (last[1], last[0])]
        return self.rng.choice(options or self.g.legal_moves())

    def use_swap(self):
        """Spend the free swap where it saves the most: a far-off tile straight home. With one
        hole, swapping two tiles makes the board unsolvable (only half of all arrangements can
        be reached by sliding), and so does moving a tile an even distance into the hole: the
        bot keeps to swaps that leave it solvable, as a player who knows would."""
        g, b, C = self.g, self.g.board, self.g.C
        dist = lambda t, c: abs(t // C - c // C) + abs(t % C - c % C)
        one_hole = b.count(None) < 2
        best = None
        for cell, t in enumerate(b):
            if t is None or t == cell or not g.movable(t):
                continue
            other = b[t]                       # whatever sits on its home
            if other is not None and not g.movable(other):
                continue
            if one_hole and (other is not None or dist(t, cell) % 2 == 0):
                continue
            gain = dist(t, cell) + (dist(other, t) - dist(other, cell) if other is not None else 0)
            if best is None or gain > best[0]:
                best = (gain, cell, t)
        if best:
            g.swap(best[1], best[2])
        return bool(best)

    def play(self, cap, swap=False):
        g, last = self.g, None
        while not g.solved() and g.moves < cap:
            if swap and not g.iced and not g.locked:  # once the board is fully open
                swap = not self.use_swap()
                self.plan = []
            if not self.plan and g.stuck():
                return "stuck"
            if not self.plan:
                self.plan = self.make_plan()
            if not self.plan or self.rng.random() < self.p:
                mv, self.plan = self.random_move(last), []
            else:
                mv = self.plan.pop(0)
                if g.board[mv[1]] is not None or not g.movable(g.board[mv[0]]):
                    self.plan = []
                    continue
            before = (bool(g.locked), bool(g.iced))
            g.move(*mv)
            last = mv
            if (bool(g.locked), bool(g.iced)) != before:
                self.plan = []                 # a lock opened or the ice broke: rethink
        return g.moves if g.solved() else "gave up"


# ── Running it ───────────────────────────────────────────────────────────────

def load_level(level_id):
    conf = json.load(open(os.path.join(LEVELS, f"level{level_id}", f"level{level_id}.json")))
    for key in ("rows", "columns", "moves", "holes"):
        conf[key] = int(conf[key])             # some older levels store these as text
    return conf


CAP = 600                  # moves after which the bot gives up (budgets are far below)


def play_runs(level_id, conf, runs, mistake_rate, seed, swap=False):
    """Moves used in each run (or "stuck" / "gave up"). The boards depend only on the level,
    run and seed, so every player and setting sees the same ones."""
    used = []
    for run in range(runs):
        base = seed * 10_000_019 + level_id * 1000 + run
        game = Game(conf, random.Random(base))
        player = Player(game, mistake_rate, random.Random(base * 7919 + int(mistake_rate * 100)))
        used.append(player.play(CAP, swap))
    return used


def run_level(args):
    """All three players at one streak level."""
    level_id, runs, seed, streak = args
    conf = load_level(level_id)
    return level_id, conf, {name: play_runs(level_id, conf, runs, p, seed, swap=streak >= 3)
                            for name, p in PROFILES.items()}


def level_stats(args):
    """The average player's moves on one level, without and with the free swap."""
    level_id, runs, seed = args
    conf = load_level(level_id)
    p = PROFILES["average"]
    return level_id, play_runs(level_id, conf, runs, p, seed), play_runs(level_id, conf, runs, p, seed, True)


# ── Streaks and tuning ───────────────────────────────────────────────────────
#
# A streak is the number of levels won in a row (at most 3); losing resets it and the level is
# played again. Streak 1 unlocks Peek (no help to the bot), 2 adds 20 moves, 3 also gives one
# free swap. So a level's first-try pass rate depends on how players arrive, which depends on
# how the levels before it went: `journey` follows that from level 1.

# First-try pass rate (streaks included) the average player should have, by difficulty.
TARGETS = {"easy": 0.90, "medium": 0.70, "hard": 0.50, "boss": 0.30}
# A lost level is replayed on no streak, so its no-streak pass rate is what every retry
# faces: it stays at least this share of the target.
RETRY_FLOOR = 0.5


def pass_rates(used, used_swap, moves):
    """First-try pass rate at streak 0, 1, 2 and 3."""
    ok = lambda us, budget: sum(isinstance(u, int) and u <= budget for u in us) / len(us)
    plain = ok(used, moves)
    return [plain, plain, ok(used, moves + STREAK_BONUS), ok(used_swap, moves + STREAK_BONUS)]


def next_arrival(arrive, rates):
    """Streak shares arriving at the next level: a first-try win adds one, anything else ends
    up at 1 (replayed from 0 until won)."""
    nxt = [0.0] * 4
    for s, (share, rate) in enumerate(zip(arrive, rates)):
        nxt[min(s + 1, 3)] += share * rate
        nxt[1] += share * (1 - rate)
    return nxt


def tune(spec_paths, runs, jobs, seed):
    """Set the moves in chapter specs so each level's first-try pass rate, streaks included,
    meets its difficulty's target for the average player, and a retry (no streak) passes at
    least RETRY_FLOOR of the target."""
    specs = [json.load(open(p)) for p in spec_paths]
    tuned = {}
    for spec in specs:
        first = (spec["chapter"] - 1) * 12 + 1
        for i, lv in enumerate(spec["levels"]):
            tuned[first + i] = lv
    last = max(tuned)
    print(f"Simulating levels 1-{last} ({runs} runs each, average player, with and without the free swap)...")
    with ProcessPoolExecutor(jobs) as pool:
        stats = {i: (u, us) for i, u, us in pool.map(level_stats, [(i, runs, seed) for i in range(1, last + 1)])}

    arrive = [1.0, 0.0, 0.0, 0.0]
    print(f"\n{'lvl':>4} {'name':<14} {'level':<6} {'target':>6}  {'moves':>9}  {'no streak':>9} "
          f"{'streak 2':>8} {'streak 3':>8}  {'arrive on streak 2+':>19}  {'first try':>9}")
    for level_id in range(1, last + 1):
        used, used_swap = stats[level_id]
        if level_id in tuned:
            lv = tuned[level_id]
            target = TARGETS[lv["difficulty"]]
            old = lv.get("moves") or load_level(level_id)["moves"]
            moves = 20
            while moves < CAP:
                rates = pass_rates(used, used_swap, moves)
                if sum(a * r for a, r in zip(arrive, rates)) >= target and rates[0] >= target * RETRY_FLOOR:
                    break
                moves += 5
            lv["moves"] = moves
            rates = pass_rates(used, used_swap, moves)
            print(f"{level_id:>4} {lv['name'][:14]:<14} {lv['difficulty']:<6} {target * 100:>5.0f}%  "
                  f"{old:>3} -> {moves:>3}  {rates[0] * 100:>8.0f}% {rates[2] * 100:>7.0f}% {rates[3] * 100:>7.0f}%  "
                  f"{(arrive[2] + arrive[3]) * 100:>18.0f}%  {sum(a * r for a, r in zip(arrive, rates)) * 100:>8.0f}%")
        else:
            rates = pass_rates(used, used_swap, load_level(level_id)["moves"])
        arrive = next_arrival(arrive, rates)

    for path, spec in zip(spec_paths, specs):
        open(path, "w").write(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    print(f"\nWrote {', '.join(os.path.basename(p) for p in spec_paths)}; rebuild those chapters to install the moves.")


def parse_levels(text):
    ids = set()
    for part in text.split(","):
        a, _, b = part.partition("-")
        ids.update(range(int(a), int(b or a) + 1))
    return sorted(ids)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--levels", help="e.g. 37-48 or 1,5,9 (default: all)")
    ap.add_argument("--chapter", type=int, help="one chapter (12 levels)")
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--streak", type=int, default=0, choices=range(4),
                    help="play every level on this streak: 2 adds 20 moves, 3 also a free swap")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--seed", type=int, default=0, help="a different seed plays different scrambles")
    ap.add_argument("--tune", metavar="SPEC", nargs="+", help="write moves into these chapter specs so the "
                    "average player's first-try pass rate, streaks included, is 90/70/50/30%% for "
                    "easy/medium/hard/boss levels")
    args = ap.parse_args()
    if args.tune:
        return tune(args.tune, args.runs, args.jobs, args.seed)

    if args.chapter:
        ids = list(range((args.chapter - 1) * 12 + 1, args.chapter * 12 + 1))
    elif args.levels:
        ids = parse_levels(args.levels)
    else:
        ids = sorted(int(d[5:]) for d in os.listdir(LEVELS) if d.startswith("level") and d[5:].isdigit())
    bonus = STREAK_BONUS if args.streak >= 2 else 0
    extra = {0: "", 1: "", 2: ", on streak 2 (+20 moves)", 3: ", on streak 3 (+20 moves and a free swap)"}

    print(f"{args.runs} runs per level and player{extra[args.streak]}.")
    print(f"{'lvl':>4} {'name':<14} {'board':<5} {'h':>1} {'blockers':<10} {'moves':>5} {'needs':>11}"
          f"  {'skilled':>7} {'average':>7} {'casual':>7}  stuck")
    rows, stuck_levels = [], []
    with ProcessPoolExecutor(args.jobs) as pool:
        for level_id, conf, res in pool.map(run_level, [(i, args.runs, args.seed, args.streak) for i in ids]):
            budget = conf["moves"] + bonus
            rate = {n: sum(isinstance(u, int) and u <= budget for u in us) / len(us) for n, us in res.items()}
            need = sorted(u for u in res["skilled"] if isinstance(u, int))
            stuck = sum(u == "stuck" for u in res["skilled"])
            needs = f"{statistics.median(need):.0f} ({need[0]}-{need[-1]})" if need else "-"
            locks, ice = conf.get("locked_tiles") or [], conf.get("ice_rows") or []
            blockers = " ".join(filter(None, [f"{len(locks)}lock" if locks else "", f"ice{len(ice)}" if ice else ""])) or "-"
            chapter = (level_id - 1) // 12 + 1
            if rows and rows[-1][0] != chapter:
                print()
            print(f"{level_id:>4} {conf.get('name', '')[:14]:<14} {conf['rows']}x{conf['columns']:<3} {conf['holes']:>1} "
                  f"{blockers:<10} {budget:>5} {needs:>11}  "
                  + "  ".join(f"{rate[n] * 100:>6.0f}%" for n in PROFILES)
                  + (f"  {stuck}/{args.runs}" if stuck else ""))
            rows.append((chapter, rate))
            stuck_levels += [level_id] if stuck else []
            sys.stdout.flush()

    print("\nChapter averages (pass rate)")
    for chapter in sorted({c for c, _ in rows}):
        rates = [r for c, r in rows if c == chapter]
        print(f"  chapter {chapter:>2}: " + "  ".join(
            f"{n} {statistics.mean(r[n] for r in rates) * 100:>3.0f}%" for n in PROFILES))
    print("\n'needs' = moves the skilled player used: median (fewest-most).")
    if stuck_levels:
        print("'stuck' = runs the game made unwinnable: the scramble walled the holes in behind locked\n"
              f"tiles, so 4 tiles can never be right and the locks never open. Levels: {stuck_levels}")


if __name__ == "__main__":
    main()
