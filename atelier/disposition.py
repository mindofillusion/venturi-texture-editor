"""Physical ROM windows and the corresponding 68000 addresses."""

LEFT, RIGHT = 0x53A054, 0x7B93C8
WINDOW = 60480
CODE = 768
TRACKS, SAMPLES, PHASES = 13, 1952, 8
POSITIONS, COLUMNS, HEIGHTS = 17, 22, (5, 2)
PROFILES = 16
PAGE = TRACKS * SAMPLES // 2
BODY = POSITIONS * PHASES * COLUMNS * sum(HEIGHTS) * 2
JOIN = 3 * PHASES * COLUMNS * 2
SOLO, DUO = 256, 96
MAPS = 25 + 6 * PHASES
SECTORS = (TRACKS - 1) * 32
WALLS = (RIGHT + PAGE * 2 + 31) & ~31
FULL = WALLS + SECTORS * 2
SPLIT = FULL + MAPS * SOLO
END = SPLIT + MAPS * DUO
assert END <= RIGHT + WINDOW
assert CODE + BODY + PROFILES * JOIN <= WINDOW
assert PROFILES <= 16 and PHASES == 8


def defines():
    # Values for both the compiler and its 68000 consumers.
    bus = lambda offset: 0x200000 + (offset & 0xFFFFF)
    values = dict(
        anchors_addr=bus(RIGHT),
        camera_addr=bus(LEFT),
        ground_addr=bus(END),
        sector_addr=bus(WALLS),
        full_addr=bus(FULL),
        split_addr=bus(SPLIT),
        sector_size=SECTORS,
        index_size=PAGE,
        samples=SAMPLES,
        track_bytes=SAMPLES,
        body_offset=CODE,
        join_offset=CODE + BODY,
        join_stride=JOIN,
        pose_stride=COLUMNS * sum(HEIGHTS) * 2,
        group_stride=JOIN // 3,
        phase_stride=2 * COLUMNS,
        split_offset=COLUMNS * HEIGHTS[0] * 2,
        rail_limit=116,
    )
    return "".join(f"{name} equ ${value:x}\n" for name, value in values.items())
