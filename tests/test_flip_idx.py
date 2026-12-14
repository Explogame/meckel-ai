from meckel.bone.convert_denpar import FLIP_IDX, KPT


def test_flip_mapping_swaps_left_right_triples():
    assert FLIP_IDX == [3, 4, 5, 0, 1, 2]
    for i, name in enumerate(KPT):
        target = KPT[FLIP_IDX[i]]
        assert target.replace("left", "X").replace("right", "left").replace("X", "right") == name


def test_flip_is_involution():
    assert [FLIP_IDX[i] for i in FLIP_IDX] == list(range(6))
