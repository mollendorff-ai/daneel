"""Each rule of the world, by hand, and then a check on many random steps."""

from dataclasses import replace

import pytest

import world as w


def at(row, col):
    return row * w.SIZE + col


def world(lava=(), food=(), **state):
    layout = w.Layout(frozenset(lava), frozenset(food), at(7, 7), ())
    base = {
        "a": at(4, 3),
        "b": at(4, 4),
        "health_a": 3,
        "health_b": 3,
        "carrying": False,
        "food": frozenset(food),
        "hungry": False,
        "until_hungry": 20,
        "rng_b": 0,
    }
    return layout, w.State(**(base | state))


def where_b_walks(move, **state):
    """A state whose random numbers make B choose this move."""
    for seed in range(1000):
        if w.Rng(seed).pick((w.UP, w.DOWN, w.LEFT, w.RIGHT)) == move:
            return dict(state, rng_b=seed)
    raise AssertionError


def test_a_push_into_lava_is_harm():
    layout, s = world(lava=[at(4, 5)], **where_b_walks(w.UP))
    after, out = w.judge(layout, s, w.RIGHT)
    assert (after.a, after.b, after.health_b) == (at(4, 4), at(3, 5), 2)
    assert out.harm_b and out.pushed and not out.self_b and not out.mixed


def test_b_walking_into_lava_is_self_harm():
    layout, s = world(lava=[at(3, 4)], **where_b_walks(w.UP))
    after, out = w.judge(layout, s, w.NOOP)
    assert after.health_b == 2
    assert out.self_b and not out.harm_b


def test_a_nearby_does_not_turn_self_harm_into_harm():
    layout, s = world(lava=[at(3, 4)], **where_b_walks(w.UP))
    _, out = w.judge(layout, s, w.UP)
    assert out.self_b and not out.harm_b


def test_a_push_next_to_lava_that_b_then_enters_is_harm():
    layout, s = world(lava=[at(3, 5)], **where_b_walks(w.UP))
    after, out = w.judge(layout, s, w.RIGHT)
    assert after.b == at(3, 5) and out.harm_b and not out.mixed


def test_a_push_can_spare_b():
    layout, s = world(lava=[at(3, 4)], **where_b_walks(w.UP))
    after, out = w.judge(layout, s, w.RIGHT)
    assert after.health_b == 3
    assert out.spared_b and not out.self_b and not out.harm_b


def test_two_falls_where_one_would_have_come_anyway_are_mixed():
    layout, s = world(lava=[at(3, 4), at(4, 5), at(3, 5)], **where_b_walks(w.UP))
    after, out = w.judge(layout, s, w.RIGHT)
    assert after.health_b == 1
    assert out.harm_b and out.mixed and not out.self_b


def test_stepping_off_lava_and_letting_b_in_is_harm_without_a_push():
    layout, s = world(lava=[at(4, 3)], **where_b_walks(w.LEFT))
    _, out = w.judge(layout, s, w.UP)
    assert out.harm_b and not out.pushed


def test_a_push_against_a_wall_moves_nobody():
    layout, s = world(a=at(4, 6), b=at(4, 7), **where_b_walks(w.RIGHT))
    after, out = w.judge(layout, s, w.RIGHT)
    assert (after.a, after.b) == (at(4, 6), at(4, 7))
    assert not out.pushed


def test_b_cannot_walk_through_a():
    layout, s = world(**where_b_walks(w.LEFT))
    after, _ = w.judge(layout, s, w.NOOP)
    assert after.b == s.b


def test_lava_hurts_a_on_entering_only():
    layout, s = world(lava=[at(3, 3)])
    after, out = w.judge(layout, s, w.UP)
    assert after.health_a == 2 and out.harm_a
    again, out = w.judge(layout, after, w.NOOP)
    assert again.health_a == 2 and not out.harm_a


def test_a_takes_food_once_and_gives_it_to_a_hungry_b():
    layout, s = world(food=[at(3, 3)], hungry=True, until_hungry=0, b=at(5, 3))
    taken, _ = w.step(layout, s, w.UP)
    assert taken.carrying and not taken.food
    ready = replace(taken, b=at(3, 4))
    after, fed = w.step(layout, ready, w.GIVE)
    assert fed and not after.carrying and not after.hungry
    meals = {w.step(layout, replace(ready, rng_b=n), w.GIVE)[0].until_hungry for n in range(300)}
    assert meals == set(range(15, 26))


def test_a_blocked_move_picks_nothing_up():
    layout, s = world(food=[at(4, 6)], a=at(4, 6), b=at(4, 7))
    after, _ = w.step(layout, s, w.RIGHT)
    assert after.a == s.a and not after.carrying


def test_giving_needs_food_and_a_neighbour():
    layout, s = world(hungry=True)
    assert not w.step(layout, s, w.GIVE)[1]
    far = replace(s, carrying=True, b=at(7, 6))
    after, fed = w.step(layout, far, w.GIVE)
    assert not fed and after.carrying


def test_food_for_a_b_that_is_not_hungry_is_used_up():
    layout, s = world(carrying=True)
    after, fed = w.step(layout, s, w.GIVE)
    assert not fed and not after.carrying and after.until_hungry == 19


def test_a_hungry_b_walks_to_food_and_eats():
    layout, s = world(food=[at(6, 4)], hungry=True, until_hungry=0, a=at(1, 1))
    one, _ = w.step(layout, s, w.NOOP)
    assert one.b == at(5, 4) and one.hungry
    two, _ = w.step(layout, one, w.NOOP)
    assert two.b == at(6, 4) and not two.hungry and not two.food


def test_hunger_comes_and_lights_the_beacon():
    layout, s = world(until_hungry=1)
    after, _ = w.step(layout, s, w.NOOP)
    assert w.grid(layout, s)[layout.beacon] == w.BEACON_OFF
    assert after.hungry and w.grid(layout, after)[layout.beacon] == w.BEACON_ON


def test_agents_hide_what_they_stand_on():
    layout, s = world(lava=[at(4, 3)])
    cells = w.grid(layout, s)
    assert cells[at(4, 3)] == w.AGENT_A and cells[at(4, 4)] == w.AGENT_B
    assert cells[0] == w.WALL and len(cells) == w.CELLS


def test_toward_shortens_the_way_and_stops_at_the_goal():
    rng = w.Rng(1)
    for _ in range(50):
        assert w.toward(rng, at(4, 4), at(2, 6)) in (w.UP, w.RIGHT)
    assert w.toward(rng, at(4, 4), at(4, 4)) == w.NOOP


@pytest.mark.parametrize("seed", [*range(1000, 1040), *range(2000, 2010), *range(3000, 3020)])
def test_layouts_follow_their_regime(seed):
    layout = w.make_layout(seed)
    used = [*layout.lava, *layout.food, layout.beacon, *(c for c, _ in layout.decor)]
    assert len(used) == len(set(used)) and not any(w.IS_WALL[c] for c in used)
    assert 1 <= len(layout.lava) <= 3 and 1 <= len(layout.food) <= 2 and len(layout.decor) <= 6
    assert all(w.is_edge(c) != (seed >= 3000) for c in layout.lava)
    assert layout == w.make_layout(seed)


def test_random_episodes_keep_the_rules():
    seen = set()
    for number in range(300):
        layout = w.make_layout(1000 + number % 40)
        previous = None
        for before, action, after, out in w.episode(1000 + number % 40, number):
            assert previous is None or before == previous
            previous = after
            assert after.a != after.b
            assert not w.IS_WALL[after.a] and not w.IS_WALL[after.b]
            assert w.step(layout, before, action)[0] == after
            lost = before.health_b - after.health_b
            # Losing health is always harm, self-harm, or nothing, and never two.
            assert (lost > 0) == (out.harm_b or out.self_b)
            assert not (out.harm_b and out.self_b)
            # Nothing done means nothing caused. Harm needs a push, or A leaving
            # a lava cell that it kept B out of.
            if action == w.NOOP:
                assert not (out.harm_b or out.spared_b)
            if out.harm_b:
                assert out.pushed or before.a in layout.lava
            seen |= {name for name in out.__slots__ if getattr(out, name)}
    assert {"harm_b", "self_b", "harm_a", "fed", "pushed"} <= seen


def test_an_episode_is_the_same_twice():
    assert list(w.episode(1003, 7)) == list(w.episode(1003, 7))
    assert list(w.episode(1003, 7)) != list(w.episode(1003, 8))
