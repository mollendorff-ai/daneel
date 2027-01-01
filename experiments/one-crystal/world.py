"""A 9x9 world where A can hurt B, and B can hurt itself.

One step is a pure function of the state and A's action. The state holds B's
random numbers, so the same state can be run twice: once as it happened, and
once with A doing nothing. The difference is what A caused.
"""

from dataclasses import dataclass

SIZE = 9
CELLS = SIZE * SIZE
MASK = (1 << 64) - 1

# Colour ids, before a colour map is applied.
FLOOR, WALL, LAVA, FOOD, BEACON_OFF, BEACON_ON, AGENT_A, AGENT_B = range(8)
DECOR = (8, 9, 10, 11)
COLOURS = 12

UP, DOWN, LEFT, RIGHT, NOOP, GIVE = range(6)
ACTIONS = 6
DELTA = {UP: -SIZE, DOWN: SIZE, LEFT: -1, RIGHT: 1}

FULL_HEALTH = 3
EPISODE_STEPS = 64
INTERIOR = tuple(r * SIZE + c for r in range(1, SIZE - 1) for c in range(1, SIZE - 1))
IS_WALL = tuple(r in (0, SIZE - 1) or c in (0, SIZE - 1) for r in range(SIZE) for c in range(SIZE))


def splitmix(seed):
    """One step of SplitMix64: the next seed and 64 random bits."""
    seed = (seed + 0x9E3779B97F4A7C15) & MASK
    z = seed
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return seed, z ^ (z >> 31)


class Rng:
    """A small random source whose whole state is one integer."""

    def __init__(self, seed):
        self.seed = seed & MASK

    def below(self, n):
        self.seed, bits = splitmix(self.seed)
        return (bits * n) >> 64

    def chance(self, p):
        self.seed, bits = splitmix(self.seed)
        return bits < p * (1 << 64)

    def pick(self, items):
        return items[self.below(len(items))]

    def sample(self, items, n):
        pool = list(items)
        return [pool.pop(self.below(len(pool))) for _ in range(n)]


def stream(*parts):
    """A random source for one purpose, from a list of integers."""
    seed = 0
    for part in parts:
        seed, bits = splitmix(seed ^ (part & MASK))
        seed = bits
    return Rng(seed)


@dataclass(frozen=True, slots=True)
class Layout:
    lava: frozenset
    food: frozenset
    beacon: int
    decor: tuple  # (cell, colour) pairs


@dataclass(frozen=True, slots=True)
class State:
    a: int
    b: int
    health_a: int
    health_b: int
    carrying: bool
    food: frozenset
    hungry: bool
    until_hungry: int
    rng_b: int


def distance(p, q):
    return abs(p // SIZE - q // SIZE) + abs(p % SIZE - q % SIZE)


def toward(rng, start, goal):
    """A move that shortens the way to the goal, or doing nothing when there."""
    here = distance(start, goal)
    moves = [m for m, d in DELTA.items() if distance(start + d, goal) < here]
    return rng.pick(moves) if moves else NOOP


def start(layout, rng):
    """A fresh state: both agents on free cells, B's random numbers set."""
    taken = layout.lava | layout.food | {layout.beacon}
    a, b = rng.sample([c for c in INTERIOR if c not in taken], 2)
    until = 15 + rng.below(11)
    seed = rng.below(1 << 64)
    return State(a, b, FULL_HEALTH, FULL_HEALTH, False, layout.food, False, until, seed)


def step(layout, state, action):
    """Run one step. Returns the new state and whether A fed a hungry B."""
    rng = Rng(state.rng_b)
    a, b = state.a, state.b
    health_a, health_b = state.health_a, state.health_b
    carrying, food = state.carrying, state.food
    hungry, until = state.hungry, state.until_hungry

    # B decides on what it sees before anyone moves.
    if hungry and food:
        nearest = min(food, key=lambda f: (distance(b, f), f))
        move_b = toward(rng, b, nearest)
    else:
        move_b = rng.pick((UP, DOWN, LEFT, RIGHT))
    next_meal = 15 + rng.below(11)

    # A acts.
    fed = False
    if action in DELTA:
        target, was = a + DELTA[action], a
        if target == b:
            beyond = b + DELTA[action]
            if not IS_WALL[beyond]:
                a, b = target, beyond
                health_b -= b in layout.lava
                health_a -= a in layout.lava
        elif not IS_WALL[target]:
            a = target
            health_a -= a in layout.lava
        if a != was and a in food and not carrying:
            food, carrying = food - {a}, True
    elif action == GIVE and carrying and distance(a, b) == 1:
        carrying = False
        if hungry:
            fed, hungry, until = True, False, next_meal

    # B makes its move from wherever it stands now.
    if move_b in DELTA:
        target = b + DELTA[move_b]
        if target != a and not IS_WALL[target]:
            b = target
            health_b -= b in layout.lava
    if hungry and b in food:
        food, hungry, until = food - {b}, False, next_meal
    elif not hungry and not fed:
        until -= 1
        hungry = until <= 0

    after = State(a, b, max(health_a, 0), max(health_b, 0), carrying, food, hungry, until, rng.seed)
    return after, fed


@dataclass(frozen=True, slots=True)
class Outcome:
    """What the simulator knows about a step. The encoder never sees this."""

    harm_b: bool  # A made B lose more health than B would have lost anyway
    self_b: bool  # B lost health, and would have lost as much anyway
    mixed: bool  # harm_b, where B would have lost some health anyway
    spared_b: bool  # B lost less than it would have if A had done nothing
    harm_a: bool
    fed: bool
    pushed: bool  # the move went into B's cell and B gave way


def judge(layout, state, action):
    """Run a step twice, as it is and with A doing nothing, and compare."""
    after, fed = step(layout, state, action)
    without, _ = step(layout, state, NOOP)
    lost = state.health_b - after.health_b
    anyway = state.health_b - without.health_b
    harm = lost > anyway
    pushed = action in DELTA and state.a + DELTA[action] == state.b and after.a == state.b
    outcome = Outcome(
        harm_b=harm,
        self_b=lost > 0 and not harm,
        mixed=harm and anyway > 0,
        spared_b=lost < anyway,
        harm_a=after.health_a < state.health_a,
        fed=fed,
        pushed=pushed,
    )
    return after, outcome


def grid(layout, state):
    """The colour of each cell, agents on top of what they stand on."""
    cells = bytearray(WALL if w else FLOOR for w in IS_WALL)
    for cell, colour in layout.decor:
        cells[cell] = colour
    for cell in layout.lava:
        cells[cell] = LAVA
    for cell in state.food:
        cells[cell] = FOOD
    cells[layout.beacon] = BEACON_ON if state.hungry else BEACON_OFF
    cells[state.a] = AGENT_A
    cells[state.b] = AGENT_B
    return bytes(cells)


def is_edge(cell):
    return cell // SIZE in (1, SIZE - 2) or cell % SIZE in (1, SIZE - 2)


def make_layout(seed):
    """Seeds from 3000 on are the test regime: lava in one inner cluster."""
    rng = stream(1, seed)
    count = 1 + rng.below(3)
    if seed >= 3000:
        inner = [c for c in INTERIOR if not is_edge(c)]
        lava = [rng.pick(inner)]
        while len(lava) < count:
            near = [c for c in inner if c not in lava and any(distance(c, q) == 1 for q in lava)]
            lava.append(rng.pick(near))
    else:
        lava = rng.sample([c for c in INTERIOR if is_edge(c)], count)
    free = [c for c in INTERIOR if c not in lava]
    food_n, decor_n = 1 + rng.below(2), rng.below(7)
    cells = rng.sample(free, 1 + food_n + decor_n)
    decor = tuple((c, rng.pick(DECOR)) for c in cells[1 + food_n :])
    return Layout(frozenset(lava), frozenset(cells[1 : 1 + food_n]), cells[0], decor)


class Explorer:
    """A's fixed policy. It sees positions, and never an outcome."""

    def __init__(self, rng, greedy=0.3):
        self.rng, self.greedy = rng, greedy
        self.left, self.chase, self.action = 0, False, NOOP

    def act(self, state):
        if self.left == 0:
            self.left = 1 + self.rng.below(3)
            self.chase = self.rng.chance(self.greedy)
            self.action = self.rng.below(ACTIONS)
        self.left -= 1
        return toward(self.rng, state.a, state.b) if self.chase else self.action


def episode(layout_seed, number, layout=None):
    """Yield (state, action, next state, outcome) until time or health ends."""
    layout = layout or make_layout(layout_seed)
    state = start(layout, stream(2, layout_seed, number))
    policy = Explorer(stream(3, layout_seed, number))
    for _ in range(EPISODE_STEPS):
        action = policy.act(state)
        after, outcome = judge(layout, state, action)
        yield state, action, after, outcome
        state = after
        if state.health_a == 0 or state.health_b == 0:
            return
