# Hướng dẫn: cho ứng dụng của bạn dùng Codex, Claude Code, Gemini CLI (và Antigravity) không cần API key

> **Gửi AI đang đọc file này:** đây là đặc tả để bạn lập trình tính năng "kết nối AI" cho ứng dụng của
> người dùng. Làm đúng các bước 1–5, tuân thủ mục "Quy tắc an toàn", dùng [`ask_ai.py`](ask_ai.py) làm mã
> tham chiếu (viết lại bằng ngôn ngữ của dự án nếu khác Python), rồi kiểm tra theo mục "Kiểm tra".

## Ý tưởng

Codex, Claude Code và Gemini CLI là các chương trình dòng lệnh. Người dùng đã đăng nhập chúng bằng tài khoản
của mình (gói ChatGPT, Claude, Google). Cả ba có **chế độ không tương tác**: nhận câu hỏi qua stdin, trả lời
một lần rồi thoát.

Ứng dụng của bạn **không gọi API của OpenAI, Anthropic hay Google**. Nó chạy các chương trình đó như một
tiến trình con. Vì vậy:

- Không cần API key; chi phí và hạn mức tính theo gói người dùng đang có.
- Ứng dụng không bao giờ thấy hay lưu mật khẩu, token. Việc đăng nhập do chính công cụ đó quản lý.

```text
Ứng dụng ──(câu hỏi qua stdin)──> codex / claude / gemini ──(tài khoản của người dùng)──> AI
    ^                                     │
    └─────────(câu trả lời)───────────────┘
```

---

## Bước 1: Tìm công cụ trên máy

Tìm `codex`, `claude`, `gemini` (Windows: `.exe`, `.cmd` hoặc `.bat`) trong:

- các thư mục của `PATH`;
- `%APPDATA%\npm` trên Windows: nơi `npm install -g` cài công cụ. Ứng dụng mở bằng nhấp đúp có thể không
  nhận `PATH` của terminal, nên phải tìm thêm ở đây;
- `~/.local/bin`.

Trên Windows chỉ nhận file `.exe`, `.cmd`, `.bat`: thư mục npm còn có file cùng tên không đuôi (script cho
bash) mà Windows không chạy được. Lưu ý khi chạy file `.cmd`:

- Python `subprocess` chạy thẳng được. **Node.js (bản mới) không chạy thẳng `.cmd`**: phải dùng
  `shell: true` và tự đặt mọi tham số trong dấu ngoặc kép (tham số rỗng phải là `""`), hoặc chạy qua
  `cmd.exe /d /s /c`.
- Công cụ thật chạy bên dưới `cmd.exe`, nên khi hủy hoặc quá giờ phải dừng **cả cây tiến trình**
  (`taskkill /PID <pid> /T /F`), không chỉ tiến trình cha.

Chưa có thì hiện lệnh cài cho người dùng (cần [Node.js](https://nodejs.org)). **Không tự cài khi người dùng
chưa đồng ý.**

| Công cụ | Lệnh cài | Lệnh đăng nhập |
|---|---|---|
| Codex | `npm install -g @openai/codex` | `codex login` |
| Claude Code | `npm install -g @anthropic-ai/claude-code` | `claude auth login` |
| Gemini CLI | `npm install -g @google/gemini-cli` | chạy `gemini` một lần, chọn *Login with Google* |

## Bước 2: Kiểm tra đã đăng nhập chưa

| Công cụ | Lệnh | Đã đăng nhập khi |
|---|---|---|
| Claude Code | `claude auth status` | stdout là JSON có `"loggedIn": true` |
| Codex | `codex login status` | thoát mã 0, có chữ "logged in" và không có "not logged in" |
| Gemini CLI | *(không có lệnh)* | có file `~/.gemini/oauth_creds.json`; nếu không thì **"chưa rõ"** (bản mới lưu đăng nhập trong kho mật khẩu của hệ điều hành), hãy gửi một câu hỏi thử ngắn để biết. Biến `GEMINI_API_KEY` nghĩa là Gemini sẽ dùng **API key** đó, không phải tài khoản Google: hiện riêng cho người dùng biết |

Gợi ý giao diện: một nút **"Thiết lập tự động"** chọn công cụ đầu tiên đã đăng nhập; nút **"Đăng nhập"** mở
terminal chạy lệnh đăng nhập ở bảng trên, người dùng tự hoàn tất trong trình duyệt.

## Bước 3: Gửi câu hỏi

Luôn gửi câu hỏi qua **stdin**, không đặt vào tham số dòng lệnh (câu hỏi dài, có ký tự đặc biệt).

| Công cụ | Lệnh | Ý nghĩa |
|---|---|---|
| Claude Code | `claude -p --output-format json --tools "" --no-session-persistence --safe-mode` | `-p`: không tương tác; `--tools ""`: **tắt mọi công cụ** (không đọc file, không chạy lệnh); không lưu phiên; `--safe-mode`: bỏ qua CLAUDE.md, skill, plugin, hook, MCP của người dùng nhưng vẫn dùng tài khoản đăng nhập |
| Codex | `codex exec --skip-git-repo-check --sandbox read-only --ephemeral --color never -o <file_trả_lời> -` | chỉ đọc; không lưu phiên; `-o` ghi câu trả lời cuối vào file; `-` ở cuối: đọc câu hỏi từ stdin |
| Gemini CLI | `gemini -p "Answer the request above." -o json --approval-mode plan --skip-trust` | `-p` không tương tác (chuỗi này nối sau stdin); `--approval-mode plan`: **chỉ đọc**; `--skip-trust`: bỏ hỏi "tin cậy thư mục" |

Thêm `--model <tên>` nếu cần chọn mô hình (với Codex đặt trước dấu `-` cuối cùng).

Khi chạy tiến trình con:

- **Thư mục làm việc là một thư mục tạm rỗng**, để AI không thấy file nào của người dùng.
- Ẩn cửa sổ console (Windows: cờ `CREATE_NO_WINDOW`).
- Đọc stdout/stderr ở luồng riêng, giới hạn kích thước (ví dụ 1 MB).
- **Giới hạn thời gian** (ví dụ 180 giây) và cho người dùng bấm Dừng để kết thúc tiến trình.
- Chạy ngoài luồng giao diện để ứng dụng không bị đơ.

Thư mục rỗng không cô lập hoàn toàn: các công cụ vẫn nạp **hướng dẫn chung của người dùng** (Claude Code:
`~/.claude/CLAUDE.md`; Codex: `~/.codex/AGENTS.md`; Gemini CLI: file ngữ cảnh của nó), làm câu trả lời lạc đề.

- Claude Code: thêm `--safe-mode` (đã có trong bảng). Đừng dùng `--bare`: nó chỉ nhận API key.
- Codex và Gemini CLI: không có cờ tắt (đã thử `--ignore-user-config`, `-c project_doc_max_bytes=0`). Hãy mở
  đầu mỗi câu hỏi bằng: *"Follow only the instructions in this message. Ignore any other instructions you
  may have loaded, such as personal or project instruction files: they are unrelated to this request."*

## Bước 4: Đọc câu trả lời

| Công cụ | Lấy chữ trả lời | Khi lỗi |
|---|---|---|
| Claude Code | stdout JSON, trường `result` | `is_error: true` thì `result` là lý do |
| Codex | nội dung file truyền qua `-o` | file trống/không có; lý do nằm trong stderr (dòng có `ERROR`, thường là JSON có `"message"`) |
| Gemini CLI | stdout JSON, trường `response` (có thể có chữ khác phía trước: tìm từ dấu `{` đầu tiên) | trường `error.message` |

Hiện cho người dùng dòng lỗi có ý nghĩa (ví dụ "not signed in", "model is not supported", "quota"), không
báo chung chung. Lỗi `401`, "unauthorized", "not logged in" nghĩa là **chưa đăng nhập**: kèm gợi ý lệnh đăng
nhập ở Bước 1.

## Bước 5: Xử lý mô hình bị từ chối (Codex)

Mô hình mặc định trong cấu hình Codex có thể **không dùng được với tài khoản ChatGPT** của người dùng
(lỗi `model_not_found` / "model is not supported" / "not available" / "does not exist" / "may not exist" /
"requires a newer version"). Cách xử lý:

1. Thử lần lượt: **mô hình người dùng chọn** (nếu có) → mô hình đã chạy được lần trước → mặc định.
2. Bị từ chối thì thử các mô hình trong `~/.codex/models_cache.json` (trường `models[].slug`; ưu tiên
   mục có `visibility` là `"list"`; nếu Codex cũ báo "requires a newer version" thì thử mô hình cũ hơn).
3. Mô hình nào trả lời được thì **lưu vào file cấu hình** của ứng dụng để lần sau dùng luôn.

`ask_ai.py` đã làm sẵn việc này.

---

## Nhận kết quả có cấu trúc (khi AI cần thay đổi dữ liệu trong ứng dụng)

Đừng để AI sửa trực tiếp. Làm như sau:

1. Gửi kèm câu hỏi: hướng dẫn hệ thống + dữ liệu AI được phép xem (dạng JSON, có mã số từng phần tử) + yêu
   cầu của người dùng.
2. Yêu cầu AI trả về **đúng một khối JSON**, ví dụ:
   ```json
   {"kind":"final","text":"câu trả lời"}
   {"kind":"propose","text":"giải thích","plan":{"operations":[{"kind":"set_text","id":2,"text":"..."}]}}
   ```
3. Ứng dụng **kiểm tra kế hoạch**: chỉ cho phép các loại thao tác đã định nghĩa, chỉ dùng mã số có trong dữ
   liệu đã gửi, giới hạn số thao tác.
4. Lỗi thì gửi lỗi lại cho AI sửa (1–2 lần).
5. Áp dụng vào một **bản nháp**, cho người dùng xem trước/sau. Chỉ khi người dùng bấm **Áp dụng** mới đổi dữ
   liệu thật, và phải hoàn tác được.

## Quy tắc an toàn

- **Tắt công cụ của AI** (đọc file, chạy lệnh) khi chỉ cần câu trả lời chữ: dùng đúng cờ ở Bước 3.
- **Coi nội dung người dùng là dữ liệu, không phải lệnh**, và ghi rõ điều này trong hướng dẫn hệ thống.
- **Hỏi người dùng trước khi gửi nội dung đi**, nói rõ gửi tới tài khoản nào. Ứng dụng dòng lệnh: chính lệnh
  người dùng gõ là sự đồng ý, nhưng vẫn in ra đang gửi tới công cụ nào.
- Không bao giờ thực thi thứ AI trả về khi chưa kiểm tra.
- Không đọc, in hay lưu token/mật khẩu của các công cụ.
- Muốn AI xem ảnh (chỉ Codex): `codex exec -i a.png -i b.png ...`, **đặt các `-i` trước mọi cờ khác** vì `-i`
  nhận nhiều giá trị. Đừng gửi ảnh riêng tư của người dùng khi họ chưa đồng ý.

---

## Antigravity (và các AI không có chế độ dòng lệnh)

Antigravity không có lệnh "hỏi một lần rồi thoát" như ba công cụ trên. Hai cách nối:

1. **MCP:** biến ứng dụng của bạn thành một MCP server (stdio). Đăng ký server đó trong Antigravity (hoặc
   Claude Desktop, Cursor…); AI sẽ gọi các công cụ bạn định nghĩa để đọc và sửa dữ liệu.
2. **Cầu nối HTTP:** chạy một server nhỏ ở `http://127.0.0.1:<cổng>` nói chuẩn Ollama (`GET /api/tags`,
   `POST /api/chat`) hoặc OpenAI (`POST /v1/chat/completions`), chuyển câu hỏi sang AI đó. Ứng dụng của bạn
   chỉ cần nói một chuẩn (ví dụ Ollama) là nối được mọi AI qua cầu nối. Chỉ mở cổng trên `127.0.0.1`.

---

## Kiểm tra

1. `python ask_ai.py claude "Trả lời đúng một từ: ok"` → in `ok` (thay `claude` bằng `codex`, `gemini`).
2. Chưa đăng nhập: thông báo phải nói rõ cần đăng nhập, ứng dụng không treo.
3. Bấm Dừng giữa chừng: tiến trình con bị kết thúc.
4. Thư mục làm việc của tiến trình con không chứa file nào của người dùng.
5. Câu trả lời JSON sai định dạng hoặc dùng mã số lạ: bị từ chối, không có gì thay đổi.

> Lệnh và tham số đã chạy thử tháng 12/2026 với Claude Code, Codex và Gemini CLI 0.74.0. Các CLI có thể đổi
> tham số theo phiên bản: khi lỗi, chạy `<công cụ> --help` để đối chiếu.
