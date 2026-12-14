from meckel.bone.measure import site_rbl, tooth_sites


def test_orthogonal_projection_not_euclidean():
    cej, apex = (0, 0), (0, 100)
    abc = (30, 20)  # wide angular defect: euclidean would inflate
    r = site_rbl(cej, abc, apex, (2, 2, 2))
    assert r["rbl_pct"] == 20.0 and r["status"] == "measured"


def test_missing_landmark_unassessable():
    r = site_rbl((0, 0), None, (0, 100), (2, 0, 2))
    assert r["status"] == "unassessable" and r["rbl_pct"] is None


def test_degenerate_axis():
    r = site_rbl((5, 5), (5, 6), (5, 5), (2, 2, 2))
    assert r["status"] == "unassessable"


def test_occluded_triggers_review():
    r = site_rbl((0, 0), (0, 30), (0, 100), (2, 1, 2))
    assert r["status"] == "review" and r["rbl_pct"] == 30.0


def test_out_of_range_clamped_to_review():
    r = site_rbl((0, 0), (0, 150), (0, 100), (2, 2, 2))
    assert r["status"] == "review" and r["rbl_pct"] == 100.0


def test_duplicated_apex_single_root_both_sites():
    tooth = {"keypoints": {
        "left_cej": [0, 0, 2], "left_abc": [0, 20, 2], "left_apex": [0, 100, 2],
        "right_cej": [10, 0, 2], "right_abc": [10, 40, 2], "right_apex": [0, 100, 2]}}
    sites = tooth_sites(tooth)
    assert sites[0]["rbl_pct"] == 20.0
    # Duplicated apex at x=0 vs right CEJ x=10 -> tilted right-site axis;
    # orthogonal projection correctly yields 39.6 (not vertical 40.0).
    assert abs(sites[1]["rbl_pct"] - 39.6) < 0.05
