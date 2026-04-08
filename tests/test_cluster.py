from cluster import build_clusters


def test_build_clusters_single_components():
    out = build_clusters(3, [])
    assert len(out) == 3
    assert sorted(out) == [[0], [1], [2]]


def test_build_clusters_chain():
    out = build_clusters(4, [(0, 1), (1, 2), (2, 3)])
    assert len(out) == 1
    assert sorted(out[0]) == [0, 1, 2, 3]


def test_build_clusters_two_groups():
    out = build_clusters(5, [(0, 1), (3, 4)])
    groups = [sorted(g) for g in out]
    assert groups == [[0, 1], [2], [3, 4]]
