# DenPAR Dataset Audit (brief priorities 1-2)

_Source: `/home/shadot/datasets/denpar` · files scanned: 8408_

## Acquisition
See docs/DENPAR_ACQUISITION.md (Zenodo 16645076, CC BY 4.0, md5 4fcecde6bfa4dc47daec83b1f7856c7f). Verified complete 2026-12-14.

## Counts (by split / directory)

- images:test: 200
- images:train: 650
- images:valid: 150
- json:test:Bone Level Annotations: 201
- json:test:Key Points Annotations: 200
- json:test:Masks (Tooth-wise): 1
- json:train:Bone Level Annotations: 651
- json:train:Key Points Annotations: 650
- json:train:Masks (Tooth-wise): 1
- json:valid:Bone Level Annotations: 151
- json:valid:Key Points Annotations: 150
- json:valid:Masks (Tooth-wise): 1
- masks:test: 1064
- masks:train: 3532
- masks:valid: 805

## Label line shapes (txt, if any)

- no txt labels found (DenPAR annotates in JSON)

## JSON key paths observed

- `Apex_Points`
- `Bone_Lines`
- `CEJ_Points`
- `Image_id`
- `Num_of_Bone_Lines`
- `annotations`
- `annotations[].area`
- `annotations[].bbox`
- `annotations[].category_id`
- `annotations[].id`
- `annotations[].image_id`
- `annotations[].iscrowd`
- `annotations[].segmentation`
- `bboxes`
- `categories`
- `categories[].id`
- `categories[].name`
- `categories[].supercategory`
- `images`
- `images[].file_name`
- `images[].height`
- `images[].id`
- `images[].width`

## Visibility-like keys: none found

## Category / label names (first 60): ['1010.jpg', '944.jpg', '990.jpg', 'bone']

## FDI-like tokens seen: ['11', '12', '13', '14', '15', '16', '17', '18', '21', '22', '23', '24', '25', '26', '27', '28', '31', '32', '33', '34', '35', '36', '37', '38', '41', '42', '43', '44', '45', '46', '47', '48']

## Metadata spreadsheets: ['Dataset/Characteristics of radiographs included.xlsx (26590 bytes)']

## JSON parse failures / skips: ['Dataset/Testing/Masks (Tooth-wise)/coco_format_instances_test.json (25140715 bytes - skipped, too large)', 'Dataset/Training/Masks (Tooth-wise)/coco_format_instances_train.json (17012605 bytes - skipped, too large)', 'Dataset/Validation/Masks (Tooth-wise)/coco_format_instances_valid.json (3838468 bytes - skipped, too large)']

## Sample annotation JSON (truncated)

### Bone Level Annotations — Dataset/Testing/Bone Level Annotations/1.json
```json
{
    "Image_id": "1.jpg",
    "Num_of_Bone_Lines": 4,
    "Bone_Lines": [
        [
            [
                233.62036223506746,
                395.50955491329483
            ],
            [
                262.8294181117534,
                408.93055684007703
            ]
        ],
        [
            [
                559.0895056398289,
                407.0761723064955
            ],
            [
                533.6503659481141,
                408.4678503832205
            ],
            [
                508.2112262563992,
                419.98669609000325
            ],
            [
                484.2536154664183,
                437.14486980167845
            ]
        ],
        [
            [
                773.9525838150288,
                450.58472254335254
            ],
            [
                801.5574450867052,
                445.20900000000006
            ],
            [
                832.538028901734,
                443.209
            ]
        ],
        [
            [
                969.842942196532,
                401.23155635838145
            ],
            [
                999.7533468208094,
                382.9278056358381
            ],
            [
                1026.288028901734,
                369.68763872832363
            ]
        ]
    ]
}
```

### Bone Level Annotations — Dataset/Testing/Bone Level Annotations/100.json
```json
{
    "Image_id": "100.jpg",
    "Num_of_Bone_Lines": 5,
    "Bone_Lines": [
        [
            [
                172.301,
                447.046
            ],
            [
                160.301,
                447.046
            ]
        ],
        [
            [
                378.30099999999993,
                466.5071676300577
            ],
            [
                403.96121965317917,
                469.8828901734104
            ]
        ],
        [
            [
                666.3392023121387,
                514.7846242774566
            ],
            [
                713.4721502890173,
                523.4089017341039
            ]
        ],
        [
            [
                838.5392543352599,
                509.12692485549127
            ],
            [
                868.4814508670518,
                479.0366994219652
            ],
            [
                895.0479248554911,
                467.5129479768784
            ]
        ],
        [
            [
                987.399,
                428.653
            ],
            [
                1011.0285838150288,
                453.97086127167637
            ],
            [
                1043.0984161849713,
                452.28283236994224
            ]
        ]
    ]
}
```

### Key Points Annotations — Dataset/Testing/Key Points Annotations/1.json
```json
{"Image_id": "1.jpg", "bboxes": [[490.0, 160.0, 805.0, 729.0], [822.0, 148.0, 1013.0, 718.0], [994.0, 114.0, 1156.0, 748.0], [243.0, 162.0, 555.0, 710.0], [12.0, 151.0, 297.0, 655.0]], "CEJ_Points": [[509.306, 371.875], [272.306, 348.875], [567.306, 357.542], [975.973, 351.209], [1035.306, 318.542], [244.639, 376.375]], "Apex_Points": [[333.964, 702.408], [509.81, 711.451], [657.635, 725.926], [860.241, 714.468], [1017.807, 738.859], [270.639, 705.209]]}
```

### Key Points Annotations — Dataset/Testing/Key Points Annotations/100.json
```json
{"Image_id": "100.jpg", "bboxes": [[132.0, 155.0, 442.0, 721.0], [319.0, 96.0, 706.0, 738.0], [583.0, 188.0, 884.0, 731.0], [14.0, 178.0, 193.0, 660.0], [835.0, 148.0, 1054.0, 675.0], [893.0, 22.0, 1158.0, 558.0]], "CEJ_Points": [[175.576, 490.541], [391.673, 497.024], [439.215, 511.071], [647.749, 489.461], [752.556, 646.132], [870.329, 600.751]], "Apex_Points": [[178.817, 162.073], [379.788, 102.646], [607.771, 196.649], [329.67561260210033, 225.3768961493582], [855.746, 151.844]]}
```

## Decision gates (answer before conversion)
1. CEJ / apex JSON schema: exact field names, per-tooth grouping, bbox format.
2. Crest representation: polyline point lists? per-image or per-tooth? site association rules.
3. FDI + orientation metadata usable as pre-fill hint (tooth-ID decision B stays clinician-confirmed).
4. Visibility: does the source encode it, or must conversion assign 0/1/2 by our rules?
5. Usable counts per official split after quality filtering.
6. Multi-rooted apex association: how are per-root apexes identified?
