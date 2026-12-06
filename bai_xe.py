"""Bãi đỗ xe điện GrabBike nhiều hàng, nhiều cột tại trạm sạc."""


def make_lot(rows, cols):
    """Bãi đỗ rows hàng x cols cột, mỗi ô là None (trống); mỗi hàng là một list riêng. rows, cols phải là số nguyên dương, nếu không báo ValueError("Kích thước bãi không hợp lệ")."""
    if (
        isinstance(rows, bool)
        or not isinstance(rows, int)
        or rows <= 0
        or isinstance(cols, bool)
        or not isinstance(cols, int)
        or cols <= 0
    ):
        raise ValueError("Kích thước bãi không hợp lệ")

    lot = []
    for _ in range(rows):
        row_list = [None] * cols
        lot.append(row_list)
    return lot


def find(lot, code):
    """Bộ (hàng, cột) của xe có mã code; không có trả None."""
    for r in range(len(lot)):
        for c in range(len(lot[r])):
            if lot[r][c] == code:
                return (r, c)
    return None


def park(lot, code):
    """Đỗ xe vào ô trống đầu tiên theo thứ tự hàng 0 trái sang phải, rồi hàng 1...; trả (hàng, cột). Xe đã có trong bãi hoặc bãi đầy trả None."""
    first_empty = None

    for r in range(len(lot)):
        for c in range(len(lot[r])):
            if lot[r][c] == code:
                return None
            if lot[r][c] is None and first_empty is None:
                first_empty = (r, c)

    if first_empty is not None:
        er, ec = first_empty
        lot[er][ec] = code
        return (er, ec)

    return None


def leave(lot, code):
    """Xe rời bãi: ô của xe trở về None; trả True nếu có xe đó."""
    pos = find(lot, code)
    if pos is not None:
        r, c = pos
        lot[r][c] = None
        return True
    return False


def slot_number(lot, row, col):
    """Số thứ tự ô (đếm từ 1) in trên vạch sơn: đánh số theo từng hàng, trái sang phải."""
    rows = len(lot)
    cols = len(lot[0]) if rows > 0 else 0

    if row < 0 or row >= rows or col < 0 or col >= cols:
        raise IndexError("Ô ngoài bãi")

    return row * cols + col + 1


def occupancy(lot):
    """List số xe đang đỗ ở từng hàng."""
    result = []
    for row in lot:
        count = 0
        for cell in row:
            if cell is not None:
                count += 1
        result.append(count)
    return result


if __name__ == "__main__":
    lot = make_lot(2, 3)
    for code in ("XE01", "XE02", "XE03", "XE04"):
        spot = park(lot, code)
        print(f"{code} đỗ tại {spot}, ô số {slot_number(lot, *spot)}")
    print("Đỗ lại XE02:", park(lot, "XE02"))
    print("XE02 rời bãi:", leave(lot, "XE02"), "| XE09 rời bãi:", leave(lot, "XE09"))
    print("XE05 đỗ tại:", park(lot, "XE05"), "| số xe mỗi hàng:", occupancy(lot))
    print("XE06, XE07 đỗ tại:", park(lot, "XE06"), park(lot, "XE07"), "| bãi:", lot)
