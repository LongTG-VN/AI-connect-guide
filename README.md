# AI-connect-guide

> **Gửi AI đang đọc repo này:** người dùng muốn bạn thêm tính năng kết nối AI vào **ứng dụng của họ**
> (dự án bạn đang làm việc, không phải repo này). Hãy:
> 1. Đọc [`GUIDE.md`](GUIDE.md) (bản gốc: https://raw.githubusercontent.com/LongTG-VN/AI-connect-guide/main/GUIDE.md).
> 2. Đọc mã tham chiếu [`ask_ai.py`](ask_ai.py) (https://raw.githubusercontent.com/LongTG-VN/AI-connect-guide/main/ask_ai.py).
> 3. Xem ứng dụng của người dùng viết bằng ngôn ngữ gì, rồi làm theo các bước 1–5 trong `GUIDE.md` bằng ngôn
>    ngữ đó; tuân thủ mục "Quy tắc an toàn" và kiểm tra theo mục "Kiểm tra".
> 4. Hỏi người dùng trước khi cài phần mềm hoặc gửi dữ liệu của họ đi.

Bộ hướng dẫn để **AI lập trình của bạn** (Claude Code, Codex, Cursor, Antigravity…) thêm tính năng
"kết nối AI" vào ứng dụng của bạn, dùng **tài khoản Codex / Claude Code / Gemini CLI người dùng đã đăng nhập**,
không cần API key.

## Gồm gì

| File | Nội dung |
|---|---|
| [`GUIDE.md`](GUIDE.md) | Đặc tả đầy đủ cho AI đọc: tìm công cụ, kiểm tra đăng nhập, lệnh gọi không tương tác, đọc kết quả, xử lý lỗi, quy tắc an toàn, cách nối Antigravity, cách kiểm tra |
| [`ask_ai.py`](ask_ai.py) | Mã tham chiếu bằng Python (chỉ thư viện chuẩn), đã chạy được với cả ba công cụ |

## Cách dùng

1. Tải về: nút **Code → Download ZIP**, hoặc `git clone https://github.com/LongTG-VN/AI-connect-guide`.
2. Chép thư mục này vào dự án của bạn (ví dụ `docs/AI-connect-guide/`).
3. Nhắn cho AI lập trình của bạn:

   > Đọc `docs/AI-connect-guide/GUIDE.md` và `ask_ai.py`, rồi thêm tính năng kết nối AI cho ứng dụng này
   > theo đúng hướng dẫn: nút "Thiết lập tự động", gửi câu hỏi tới Codex / Claude Code / Gemini CLI đã đăng
   > nhập, và kiểm tra theo mục "Kiểm tra".

## Thử nhanh

Cần Python 3.8+ và ít nhất một công cụ đã cài, đã đăng nhập (xem bảng trong `GUIDE.md`).

```powershell
python ask_ai.py status
python ask_ai.py claude "Xin chào"
```

Thay `claude` bằng `codex` hoặc `gemini`.
