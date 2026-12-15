import pytest
from mount_solver import COMPONENTS, SUPPORT_X, isolation, reactions


def test_force_and_moment_balance():
    loads, _, _ = reactions(COMPONENTS, SUPPORT_X, [200, 600, 300])
    assert sum(loads) == pytest.approx(sum(m for _, m, _ in COMPONENTS))
    assert sum(p * x for p, x in zip(loads, SUPPORT_X)) == pytest.approx(
        sum(m * x for _, m, x in COMPONENTS))


def test_two_supports_match_hand_statics():
    # 100 kg at 300 mm on supports at 0 and 400 mm: 25 kg and 75 kg
    loads, _, _ = reactions([("m", 100, 300)], (0, 400, 900), [50, 90, 0])
    assert loads == pytest.approx([25, 75, 0])


def test_symmetric_equal_springs_share_equally():
    loads, _, slope = reactions([("m", 90, 500)], (0, 500, 1000), [10, 10, 10])
    assert loads == pytest.approx([30, 30, 30])
    assert slope == pytest.approx(0)


def test_one_support_is_rejected():
    with pytest.raises(ValueError):
        reactions([("m", 90, 500)], (0, 500, 1000), [10, 0, 0])


def test_undamped_isolation_hand_value():
    # 80 % isolation needs (f/fn)^2 = 6, i.e. about 2.39 mm at 1500 rpm
    assert isolation(2.386, 1500, 0) == pytest.approx(0.80, abs=1e-3)
