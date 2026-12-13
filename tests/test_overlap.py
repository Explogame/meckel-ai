from meckel.io.overlap import conflict_pairs, iou, ios


def test_cross_class_overlap_conflicts():
    boxes = [(0, 0, 10, 10), (2, 2, 12, 12)]
    assert conflict_pairs(boxes, ["caries", "periapical_lesion"]) == [(0, 1)]


def test_same_class_overlap_is_not_a_conflict():
    boxes = [(0, 0, 10, 10), (2, 2, 12, 12)]
    assert conflict_pairs(boxes, ["caries", "caries"]) == []


def test_disjoint_boxes_no_conflict():
    boxes = [(0, 0, 10, 10), (50, 50, 60, 60)]
    assert conflict_pairs(boxes, ["caries", "periapical_lesion"]) == []


def test_containment_detected_via_ios():
    boxes = [(0, 0, 100, 100), (40, 40, 50, 50)]
    assert ios(boxes[0], boxes[1]) == 1.0
    assert conflict_pairs(boxes, ["periapical_lesion", "caries"]) == [(0, 1)]


def test_iou_basic():
    assert iou((0, 0, 10, 10), (0, 0, 10, 10)) == 1.0
    assert iou((0, 0, 10, 10), (20, 20, 30, 30)) == 0.0
