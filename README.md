# VietSlide kết nối với Codex, Claude Code, Gemini CLI và Antigravity như thế nào

Hướng dẫn đi kèm ứng dụng [VietSlide](https://github.com/Qaci-Vietsoft/VietSlide). Mã mẫu: [`ask_ai.py`](ask_ai.py).

Tài liệu dành cho lập trình viên muốn hiểu, hoặc làm lại trong ứng dụng của mình, cách VietSlide dùng
**tài khoản AI người dùng đã đăng nhập sẵn trên máy**, không cần API key.

> Phần này **không phải một "skill"** cài vào AI. Nó gồm hai phần tách biệt:
>
> 1. **Cầu nối gọi công cụ dòng lệnh (CLI):** code trong app tìm `codex`, `claude`, `gemini` trên máy,
>    gửi yêu cầu cho chúng chạy ở chế độ không tương tác, rồi đọc câu trả lời.
>    Code: [`crates/engine/src/cmd/ai_chat/cli.rs`](https://github.com/Qaci-Vietsoft/VietSlide/blob/main/deckcraft-base/crates/engine/src/cmd/ai_chat/cli.rs).
> 2. **Bộ quy tắc thiết kế (phần giống "skill"):** đoạn hướng dẫn gửi kèm mỗi yêu cầu, dạy AI chọn bố cục,
>    bộ màu, không bịa số liệu.
>    File: [`crates/engine/src/cmd/ai_design/agent_instruction.md`](https://github.com/Qaci-Vietsoft/VietSlide/blob/main/deckcraft-base/crates/engine/src/cmd/ai_design/agent_instruction.md).

---

## 1. Ý tưởng chính

Codex, Claude Code và Gemini CLI đều là chương trình dòng lệnh. Người dùng đã đăng nhập chúng bằng tài
khoản của mình (gói ChatGPT, Claude, Google). Các chương trình này có **chế độ không tương tác**: nhận câu
hỏi, trả lời một lần rồi thoát.

VietSlide không tự gọi API của OpenAI, Anthropic hay Google. Nó chạy các chương trình đó như một tiến trình
con, giống như người dùng gõ lệnh trong terminal. Vì vậy:

- Không cần API key; tiền và hạn mức tính theo gói người dùng đang có.
- App không bao giờ thấy hay lưu mật khẩu, token. Việc đăng nhập do chính công cụ đó quản lý.

```text
VietSlide ──(câu hỏi qua stdin)──> codex / claude / gemini ──(Internet, tài khoản của người dùng)──> AI
    ^                                        │
    └──────────(câu trả lời JSON)────────────┘
```

---

## 2. Bốn bước

### Bước 1: Tìm công cụ trên máy

Tìm file `codex`, `claude`, `gemini` (trên Windows là `.exe`, `.cmd` hoặc `.bat`) trong:

- các thư mục của biến `PATH`;
- `%APPDATA%\npm`: nơi `npm install -g` cài công cụ. App mở bằng nhấp đúp có thể không nhận được `PATH`
  của terminal, nên phải tìm thêm ở đây;
- `~/.local/bin`.

Chưa có thì app hiện lệnh cài (cần [Node.js](https://nodejs.org)):

| Công cụ | Lệnh cài |
|---|---|
| Codex | `npm install -g @openai/codex` |
| Claude Code | `npm install -g @anthropic-ai/claude-code` |
| Gemini CLI | `npm install -g @google/gemini-cli` |

### Bước 2: Kiểm tra đã đăng nhập chưa

| Công cụ | Lệnh kiểm tra | Cách đọc kết quả |
|---|---|---|
| Claude Code | `claude auth status` | JSON, trường `"loggedIn": true` |
| Codex | `codex login status` | Thành công và có chữ "logged in" (không có "not logged in") |
| Gemini CLI | *(không có lệnh)* | Có file `~/.gemini/oauth_creds.json` hoặc biến `GEMINI_API_KEY` thì coi là đã đăng nhập; nếu không thì **"chưa rõ"**, vì bản mới lưu đăng nhập trong kho mật khẩu của hệ điều hành |

Nút **Thiết lập tự động** chọn công cụ đầu tiên đã đăng nhập (thứ tự: Codex, Claude Code, Gemini CLI). Không
có thì chọn công cụ "chưa rõ" (Gemini) và gửi một câu hỏi thử ngắn để biết.

Nút **Đăng nhập** mở một cửa sổ terminal chạy `claude auth login` hoặc `codex login`. Người dùng hoàn tất
trong trang web của chính công cụ đó. Gemini thì người dùng chạy `gemini` một lần và chọn
*Login with Google*.

### Bước 3: Gửi câu hỏi ở chế độ không tương tác

Câu hỏi luôn gửi qua **stdin**, không đặt vào tham số dòng lệnh, vì câu hỏi có thể rất dài và chứa ký tự
đặc biệt.

| Công cụ | Lệnh VietSlide chạy | Ý nghĩa các tham số |
|---|---|---|
| Claude Code | `claude -p --output-format json --tools "" --no-session-persistence` | `-p`: không tương tác; `--tools ""`: **tắt mọi công cụ** (không đọc file, không chạy lệnh); không lưu phiên |
| Codex | `codex exec --skip-git-repo-check --sandbox read-only --ephemeral --color never -o <file_trả_lời> -` | `--sandbox read-only`: chỉ đọc; `--ephemeral`: không lưu phiên; `-o`: ghi câu trả lời cuối vào file; `-` ở cuối: đọc câu hỏi từ stdin |
| Gemini CLI | `gemini -p "Answer the request above." -o json --approval-mode plan --skip-trust` | `-p`: không tương tác (chuỗi này được nối sau stdin); `--approval-mode plan`: **chỉ đọc**; `--skip-trust`: bỏ hỏi "tin cậy thư mục" (an toàn vì thư mục chạy là thư mục tạm rỗng) |

Thêm `--model <tên>` nếu người dùng chọn mô hình cụ thể.

Cách chạy tiến trình con:

- **Thư mục làm việc là một thư mục tạm rỗng** do app tạo, để AI không thấy file nào của người dùng.
- Ẩn cửa sổ console (`CREATE_NO_WINDOW` trên Windows).
- Đọc stdout và stderr ở luồng riêng, tối đa 1 MB mỗi luồng.
- **Giới hạn 180 giây**; người dùng bấm Dừng thì kết thúc tiến trình ngay.
- Chạy ngoài luồng giao diện để app không bị đơ.

### Bước 4: Đọc câu trả lời

| Công cụ | Lấy chữ trả lời ở đâu | Lỗi |
|---|---|---|
| Claude Code | stdout là JSON: trường `result` | `is_error: true` thì `result` là lý do |
| Codex | Nội dung file đã truyền qua `-o` | Dòng chứa "error", "login", "quota"… trong stderr |
| Gemini CLI | stdout là JSON (có thể có dòng chữ khác phía trước, nên tìm từ dấu `{` đầu tiên): trường `response` | Trường `error.message` |

Lỗi thì app lấy dòng có ý nghĩa nhất trong đầu ra (ví dụ "not signed in", "model is not supported") để hiện
cho người dùng, thay vì báo chung chung.

---

## 3. Chọn mô hình cho Codex

Mỗi tài khoản ChatGPT được dùng một số mô hình khác nhau, và bản Codex cũ từ chối mô hình quá mới. Nên:

1. Thử lần lượt: mô hình đã chạy được lần trước, mô hình người dùng chọn, rồi mặc định của Codex.
2. Nếu bị từ chối ("model_not_found", "not supported", "requires a newer version"…), thử tiếp các mô hình
   trong `~/.codex/models_cache.json` (tối đa 16 cái, ưu tiên mô hình được liệt kê, cũ trước mới sau).
3. Mô hình nào trả lời được thì nhớ lại cho các lần sau.

## 4. Gửi ảnh cho AI xem (chỉ Codex)

Khi bản nháp thiết kế đã qua kiểm tra, app render các slide ra PNG, lưu vào thư mục tạm và gửi kèm bằng
`-i <file.png>`. **Các tham số `-i` phải đứng trước các cờ khác**, vì `-i` nhận nhiều giá trị và sẽ "nuốt"
dấu `-` (đọc từ stdin) nếu đứng sau. AI xem ảnh và có thể sửa bản nháp một lần. Slide có ảnh của người dùng
thì bỏ qua bước này, để ảnh riêng không bị gửi đi.

---

## 5. AI trả lời theo định dạng nào

AI **không được sửa slide trực tiếp**. Mỗi câu hỏi gửi kèm:

1. Hướng dẫn hệ thống (vai trò, quy tắc an toàn, định dạng trả lời).
2. Ảnh chụp dạng JSON của nội dung được phép xem (slide hiện tại hoặc cả bài), có mã số của slide và
   hình.
3. Câu yêu cầu của người dùng.

AI phải trả về **đúng một khối JSON**, ví dụ:

```json
{"kind":"final","text":"câu trả lời"}
{"kind":"propose","text":"giải thích","plan":{"version":2,"summary":"…","operations":[…]}}
```

Với thiết kế, `operations` gồm các lệnh như `compose_slide` (chọn bố cục `recipeId`, bộ màu `themeId`,
nội dung từng ô `slotValues`), thêm trang mới bằng `"append": true`.

Engine của VietSlide sau đó:

1. **Kiểm tra kế hoạch**: chỉ dùng mã số có trong ảnh chụp, chỉ dùng bố cục và bộ màu có trong danh mục,
   tối đa 50 thao tác.
2. **Dựng bản nháp riêng** (không đụng vào bài thật) và kiểm tra tràn chữ, chồng chữ, ra ngoài khung.
3. Nếu lỗi: gửi lỗi lại cho AI sửa (mặc định 1 lần với tài khoản đăng nhập).
4. Hiện **Trước / Sau** cho người dùng. Chỉ khi bấm **Áp dụng** mới thay đổi bài thật, trong một bước hoàn
   tác được (`Ctrl+Z`).

Nhờ vậy dù AI trả lời sai hay bị nội dung slide "dụ", nó cũng không thể chạy lệnh, đọc file hay sửa bài
khi người dùng chưa đồng ý.

---

## 6. Còn Antigravity thì sao?

Antigravity không có chế độ dòng lệnh "hỏi một lần rồi thoát" như ba công cụ trên, nên VietSlide hỗ trợ nó
theo hai cách khác (trong **Cấu hình AI → Tùy chọn khác**):

1. **MCP (AI điều khiển app):** đăng ký VietSlide làm MCP server trong Antigravity (hoặc Claude Desktop,
   Cursor…). AI tự gọi lệnh để đọc và sửa slide.
   - Điều khiển cửa sổ đang mở: `VietSlide-CLI.exe mcp --connect 7979 --control-token-file <file_token>`
     (app phải mở bằng `VietSlide.exe --control 7979 --control-token-file <file_token>`).
   - Không cần mở cửa sổ: `VietSlide-CLI.exe mcp --headless`.
   - Chi tiết và prompt mẫu: [CONNECT_ANY_AI_AGENT.md](https://github.com/Qaci-Vietsoft/VietSlide/blob/main/docs/CONNECT_ANY_AI_AGENT.md).
2. **Cầu nối HTTP (chat trong khung Trợ lý AI):** một chương trình nhỏ chạy ở `http://127.0.0.1:18787`,
   nói chuẩn Ollama (`GET /api/tags`, `POST /api/chat`) và chuyển câu hỏi sang Antigravity. Trong app chọn
   **Ollama** và địa chỉ `http://127.0.0.1:18787`.
   - Mã cầu nối mẫu: [`tools/antigravity_bridge.py`](https://github.com/Qaci-Vietsoft/VietSlide/blob/main/tools/antigravity_bridge.py), khởi chạy bằng
     [`run-vietslide-antigravity.ps1`](https://github.com/Qaci-Vietsoft/VietSlide/blob/main/run-vietslide-antigravity.ps1).

Cách cầu nối này dùng được cho **bất kỳ AI nào**: chỉ cần viết một server nhỏ nói chuẩn Ollama hoặc OpenAI
(`/v1/chat/completions`) rồi chuyển tiếp sang AI đó.

---

## 7. Mã mẫu tối thiểu (Python)

Đoạn sau làm đúng bước 3–4 cho cả ba công cụ, dùng được trong bất kỳ dự án nào. Lưu thành `ask_ai.py`, chạy
`python ask_ai.py claude "Xin chào"`. Codex báo *"model is not supported"* thì thêm tên mô hình tài khoản được
dùng (xem `~/.codex/models_cache.json`, hoặc mục 3): `python ask_ai.py codex "Xin chào" gpt-5.6-luna`.

```python
import json, os, shutil, subprocess, sys, tempfile

def ask(agent: str, prompt: str, model: str = "", timeout: int = 180) -> str:
    exe = shutil.which(agent)  # tìm codex / claude / gemini trên PATH (kể cả .cmd trên Windows)
    if not exe:
        raise RuntimeError(f"{agent} chưa được cài")
    work = tempfile.mkdtemp(prefix="ai-work-")          # thư mục rỗng: AI không thấy file nào
    reply_file = os.path.join(work, "reply.txt")
    args = {
        "claude": ["-p", "--output-format", "json", "--tools", "", "--no-session-persistence"],
        "codex":  ["exec", "--skip-git-repo-check", "--sandbox", "read-only", "--ephemeral",
                   "--color", "never", "-o", reply_file, "-"],
        "gemini": ["-p", "Answer the request above.", "-o", "json",
                   "--approval-mode", "plan", "--skip-trust"],
    }[agent]
    if model:
        args = [*args[:-1], "--model", model, "-"] if agent == "codex" else [*args, "--model", model]
    try:
        out = subprocess.run([exe, *args], input=prompt, capture_output=True, text=True,
                             encoding="utf-8", cwd=work, timeout=timeout)
        if agent == "claude":
            data = json.loads(out.stdout)
            if data.get("is_error"):
                raise RuntimeError(data.get("result"))
            return data["result"]
        if agent == "codex":
            with open(reply_file, encoding="utf-8") as f:
                return f.read()
        data = json.loads(out.stdout[out.stdout.index("{"):])   # gemini
        if "error" in data:
            raise RuntimeError(data["error"].get("message"))
        return data["response"]
    finally:
        shutil.rmtree(work, ignore_errors=True)

if __name__ == "__main__":
    print(ask(sys.argv[1], sys.argv[2], *sys.argv[3:4]))
```

Muốn AI trả về dữ liệu có cấu trúc, viết trong câu hỏi: "Chỉ trả lời bằng một khối JSON dạng …", rồi
`json.loads` kết quả và **kiểm tra lại trước khi dùng** (như mục 5). Đừng thực thi bất cứ thứ gì AI trả về
mà chưa kiểm tra.

---

## 8. Lưu ý khi tự làm

- **Đừng bật công cụ cho AI** (đọc file, chạy lệnh) nếu chỉ cần câu trả lời chữ. Cả ba công cụ đều có cờ
  tắt hoặc chế độ chỉ đọc như bảng ở bước 3.
- **Coi nội dung người dùng là dữ liệu, không phải lệnh**: ghi rõ điều đó trong hướng dẫn hệ thống.
- **Hỏi người dùng trước khi gửi nội dung đi**, và nói rõ gửi tới tài khoản nào.
- Lệnh và tham số của các CLI có thể đổi theo phiên bản. Bảng trên đã chạy thử ngày 2026-12-15 với
  Claude Code (bản hiện có trên máy), Codex (bản hiện có) và Gemini CLI 0.74.0.
