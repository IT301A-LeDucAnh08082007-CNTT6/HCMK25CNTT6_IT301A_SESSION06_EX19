# Phân tích và thiết kế: bãi đỗ xe điện

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu)                                                            | Trả về khi hợp lệ                                                                                                                                  | Trả về trong các bẫy                                                                                                                      |
| --------------------- | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `make_lot`          | `rows`, `cols`: số nguyên dương (`int`, `> 0`), không chấp nhận `bool` | List lồng nhau `rows x cols`, mỗi ô là `None`; mỗi hàng là một list riêng (không dùng chung tham chiếu)                                | `rows` hoặc `cols` không hợp lệ (bool, không phải int, hoặc `<= 0`) → ném `ValueError("Kích thước bãi không hợp lệ")` |
| `find`              | `lot`: list lồng nhau biểu diễn bãi; `code`: mã xe (ví dụ `str`)           | Bộ `(r, c)` (hàng, cột) của ô đầu tiên tìm thấy xe có mã `code` (duyệt từ trên xuống, trái sang phải)                            | Không có xe `code` trong bãi → trả `None`                                                                                            |
| `park`              | `lot`: list lồng nhau biểu diễn bãi; `code`: mã xe cần đỗ                   | Bộ `(r, c)` của ô trống đầu tiên theo thứ tự hàng 0 trái sang phải, rồi hàng 1...; đồng thời gán `lot[r][c] = code`              | Xe đã có trong bãi → trả `None` (không đổi dữ liệu); bãi đầy (không còn ô `None`) → trả `None`                       |
| `leave`             | `lot`: list lồng nhau biểu diễn bãi; `code`: mã xe cần rời bãi              | `True` nếu tìm thấy xe: đặt ô tương ứng về `None`                                                                                        | Không có xe `code` trong bãi → `False` (bãi không đổi)                                                                            |
| `slot_number`       | `lot`: list lồng nhau biểu diễn bãi; `row`, `col`: chỉ số hàng/cột (int)  | Số thứ tự ô in trên vạch sơn (đếm từ 1), đánh theo từng hàng trái sang phải: `row * cols + col + 1`                                  | `row`/`col` ngoài biên (kể cả chỉ số âm) hoặc bãi rỗng → ném `IndexError("Ô ngoài bãi")`                                 |
| `occupancy`         | `lot`: list lồng nhau biểu diễn bãi                                               | List số xe đang đỗ ở từng hàng (đếm số ô khác `None` trên mỗi hàng), ví dụ bãi 2x3 có 3 xe hàng 0 và 1 xe hàng 1 → `[3, 1]` | Bãi rỗng (`[]`) → trả `[]`; không có bẫy đặc biệt khác                                                                         |

## 2. Sơ đồ tham chiếu; kiểm chứng bằng is

Bãi được lưu dạng list lồng nhau: `lot` là list chứa các list con (mỗi list con là một hàng). Mỗi hàng phải là một đối tượng list riêng để thao tác trên một ô không làm ảnh hưởng hàng khác.

```text
lot = make_lot(2, 3)

lot  --->  [  ref_h0 ,  ref_h1  ]
               |          |
               v          v
            [None,None,None]   [None,None,None]   (2 đối tượng list khác nhau)

Kiểm chứng:
lot[0] is lot[1]        -> False  (mỗi hàng là một list riêng)
lot[0][0] = "X"         -> chỉ hàng 0 đổi, hàng 1 vẫn [None, None, None]
```

Cách sai (không dùng): `[[None] * 3] * 2` tạo list ngoài chứa cùng một tham chiếu hàng lặp lại.

```text
bad = [[None] * 3] * 2
bad  --->  [  ref_h ,  ref_h  ]
                 \      /
                  v    v
              [None,None,None]   (cùng 1 đối tượng list)

Kiểm chứng:
bad[0] is bad[1]        -> True
bad[0][0] = "X"         -> cả bad[0] và bad[1] đều thành ["X", None, None] (lỗi)
```

Trong `make_lot`, code tạo hàng mới ở mỗi vòng lặp: `row_list = [None] * cols` rồi `append`, nên các hàng độc lập.

## 3. Công thức số ô và công thức ngược

Gọi `cols = số cột của bãi` (số ô trên mỗi hàng). Đánh số ô từ 1, theo từng hàng, từ trái sang phải.

- Công thức số ô (từ tọa độ sang số vạch sơn):

  - `slot = row * cols + col + 1`
  - Ý nghĩa: trước hàng `row` đã có `row * cols` ô, cộng thêm `col` ô đứng trước trong cùng hàng, cộng 1 vì đánh số từ 1.
  - Ví dụ với bãi 3 hàng x 4 cột: `(0,0) -> 1`, `(1,0) -> 5`, `(2,3) -> 12`.
- Công thức ngược (từ số vạch sơn sang tọa độ), với `slot` bắt đầu từ 1:

  - `row = (slot - 1) // cols`
  - `col = (slot - 1) % cols`
  - Ví dụ với `cols = 4`: `1 -> (0,0)`, `5 -> (1,0)`, `12 -> (2,3)`.

## 4. Số ô phải xét trong park; duyệt một lần

`park(lot, code)` cần thỏa hai ràng buộc: xe `code` chưa có trong bãi, và bãi còn ô trống.

- Cách ngây thơ (2 lần duyệt): gọi `find(lot, code)` để kiểm tra trùng (`R*C` ô trong trường hợp xấu nhất), rồi duyệt lại để tìm ô `None` đầu tiên (thêm `R*C` ô). Tổng có thể lên tới khoảng `2 * R * C` ô.
- Cách trong `bai_xe.py` (1 lần duyệt): duyệt toàn bộ bãi đúng 1 lần theo thứ tự hàng 0 trái sang phải, rồi hàng 1...
  - Khi gặp `lot[r][c] == code`: trả `None` ngay (xe đã có, không đổi dữ liệu).
  - Khi gặp ô `None` đầu tiên: chỉ lưu vào `first_empty` (chưa gán ngay), vì có thể gặp mã trùng ở phía sau.
  - Sau vòng lặp: nếu có `first_empty` thì gán xe vào đó và trả tọa độ; nếu không thì bãi đầy, trả `None`.

Số ô phải xét:

- Tốt nhất: `1` ô (ô đầu tiên đã là đúng xe trùng).
- Xấu nhất: `R * C` ô (không trùng và phải quét hết bãi để chắc chắn; ô trống đầu tiên có thể ở cuối hoặc không có).
- Không bao giờ vượt quá `R * C` ô vì chỉ duyệt một lần.

## 5. Độ phức tạp

| Hàm                           | Thời gian                                                                               | Bộ nhớ phụ                                                 |
| ------------------------------ | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| `make_lot(rows, cols)`       | `O(R * C)` (tạo `R` hàng, mỗi hàng `C` ô)                                     | `O(R * C)` cho bãi mới tạo                               |
| `find(lot, code)`            | `O(R * C)` trường hợp xấu nhất (không có hoặc nằm cuối); tốt nhất `O(1)` | `O(1)`                                                      |
| `park(lot, code)`            | `O(R * C)` trường hợp xấu nhất (duyệt 1 lần toàn bãi); tốt nhất `O(1)`    | `O(1)` (chỉ biến `first_empty`)                         |
| `leave(lot, code)`           | `O(R * C)` do gọi `find`                                                            | `O(1)`                                                      |
| `slot_number(lot, row, col)` | `O(1)`                                                                                 | `O(1)`                                                      |
| `occupancy(lot)`             | `O(R * C)` (duyệt mọi ô để đếm)                                                 | `O(R)` cho list kết quả (một giá trị đếm mỗi hàng) |

## Nghiên cứu mở rộng

List lồng nhau và list phẳng:

| Cách lưu | Bộ nhớ (byte) | 1 triệu lần đọc (giây) |
| ---------- | --------------- | --------------------------- |
| Lồng nhau | 8.064.856       | 0.084900                    |
| Phẳng     | 8.000.056       | 0.197179                    |

Phiên bản Python và máy đo:

- Python 3.12.10 (64-bit, MSC v.1943)
- Windows 10
- Đo trên bãi giả lập 1000 x 1000 (1.000.000 ô), đọc ngẫu nhiên 1.000.000 lần bằng `timeit.repeat(..., number=1, repeat=5)` lấy giá trị nhỏ nhất. Bộ nhớ đo bằng `sys.getsizeof` (list ngoài + các list con cho cách lồng nhau; một list phẳng cho cách phẳng), mang tính ước lượng cấu trúc list ở mức Python.

Lựa chọn cho trạm sạc:

- Với bãi đỗ thực tế tại trạm sạc GrabBike, kích thước thường nhỏ (vài hàng x vài cột), nên **list lồng nhau** là lựa chọn phù hợp: biểu diễn trực quan theo đúng hàng/cột, dễ thao tác `lot[row][col]`, dễ in/kiểm tra, và đúng với API bài yêu cầu.
- List phẳng tiết kiệm bộ nhớ hơn một chút (ít đối tượng list con hơn) và phù hợp khi cần tối ưu cho dữ liệu rất lớn hoặc thao tác số học/vector hóa. Trong phép đo Python thuần ở trên, cách lồng nhau đọc nhanh hơn do truy cập chỉ mục trực tiếp `lot[r][c]` còn cách phẳng phải tính thêm `r*cols + c` trong vòng lặp Python; vì vậy với bài toán này, ưu tiên cách lồng nhau.

Nguồn đã đọc:

- Tài liệu Python: `list` (list lồng nhau, tham chiếu đối tượng), `sys.getsizeof`, `timeit`.
- Ghi chú bài: yêu cầu mỗi hàng là một list riêng, duyệt theo thứ tự hàng/cột, và công thức đánh số ô.
