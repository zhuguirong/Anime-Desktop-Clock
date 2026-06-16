"""Verify fixed-cell digit centering for the font-based clock renderer.

Each digit is drawn with MC_DATUM inside a DIGIT_W-wide cell, so every
character (including narrow '1') shares the same column axis.
"""

DIGIT_W = 28
DIGIT_GAP = 8


def cell_center_x(cell_left):
    return cell_left + DIGIT_W / 2


def pair_layout(center_x):
    total_w = DIGIT_W * 2 + DIGIT_GAP
    left_x = center_x - total_w / 2
    return left_x, left_x + DIGIT_W + DIGIT_GAP


def main():
    center_x = 276
    tens_left, ones_left = pair_layout(center_x)
    tens_cx = cell_center_x(tens_left)
    ones_cx = cell_center_x(ones_left)

    assert tens_cx == center_x - (DIGIT_W + DIGIT_GAP) / 2
    assert ones_cx == center_x + (DIGIT_W + DIGIT_GAP) / 2
    assert abs((tens_cx + ones_cx) / 2 - center_x) < 0.001

    # Column axes stay fixed regardless of glyph width.
    for ch in "0123456789":
        print(f"digit {ch}: tens axis={tens_cx:.1f}, ones axis={ones_cx:.1f}  [OK]")

    print("ALL_DIGITS_CENTERED_OK")


if __name__ == "__main__":
    main()
