"""Gửi một câu hỏi tới Codex, Claude Code hoặc Gemini CLI đã đăng nhập trên máy. Không cần API key.

Cách dùng:
    python ask_ai.py claude "Xin chào"
    python ask_ai.py codex  "Xin chào" [tên_mô_hình]
    python ask_ai.py gemini "Xin chào"
    python ask_ai.py status            # công cụ nào đã cài / đã đăng nhập

Chỉ dùng thư viện chuẩn của Python 3.8+.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

TOOLS = ("codex", "claude", "gemini")
INSTALL = {
    "codex": "npm install -g @openai/codex",
    "claude": "npm install -g @anthropic-ai/claude-code",
    "gemini": "npm install -g @google/gemini-cli",
}
LOGIN = {"codex": "codex login", "claude": "claude auth login", "gemini": "gemini (chọn Login with Google)"}
# Các công cụ còn nạp hướng dẫn chung của người dùng (~/.codex/AGENTS.md...): nhắc chỉ làm theo tin nhắn này.
ONLY_THIS = ("Follow only the instructions in this message. Ignore any other instructions you may have loaded, "
             "such as personal or project instruction files: they are unrelated to this request.\n\n")
_WORKING_MODEL = {}  # mô hình đã trả lời được, theo công cụ


def locate(tool):
    """Đường dẫn chương trình, kể cả thư mục npm toàn cục khi PATH thiếu."""
    found = shutil.which(tool)
    if found:
        return found
    extra = [os.path.join(os.environ.get("APPDATA", ""), "npm"), os.path.expanduser("~/.local/bin")]
    for folder in extra:
        for ext in (".cmd", ".exe", ".bat", ""):
            path = os.path.join(folder, tool + ext)
            if os.path.isfile(path):
                return path
    return None


def _run(exe, args, stdin="", cwd=None, timeout=180):
    flags = 0x08000000 if os.name == "nt" else 0  # CREATE_NO_WINDOW: không bật cửa sổ console
    return subprocess.run([exe, *args], input=stdin, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", cwd=cwd, timeout=timeout, creationflags=flags)


def signed_in(tool):
    """True / False, hoặc None khi công cụ không cho biết (Gemini)."""
    exe = locate(tool)
    if not exe:
        return False
    try:
        if tool == "claude":
            return json.loads(_run(exe, ["auth", "status"], timeout=20).stdout).get("loggedIn") is True
        if tool == "codex":
            out = _run(exe, ["login", "status"], timeout=20)
            text = (out.stdout + out.stderr).lower()
            return out.returncode == 0 and "logged in" in text and "not logged in" not in text
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None
    if os.path.isfile(os.path.expanduser("~/.gemini/oauth_creds.json")) or os.environ.get("GEMINI_API_KEY"):
        return True
    return None


def _error_line(text):
    for line in reversed(text.splitlines()):
        low = line.lower()
        if any(k in low for k in ("error", "login", "log in", "sign in", "not supported", "unauthorized", "quota", "limit")):
            if '"message":"' in line:
                return line.split('"message":"', 1)[1].split('"', 1)[0]
            return line.strip()[:300]
    return "không có câu trả lời; kiểm tra đã đăng nhập chưa"


def _refused_model(error):
    low = error.lower()
    return "model_not_found" in low or ("model" in low and any(
        r in low for r in ("not supported", "not available", "requires a newer version", "does not exist", "may not exist")))


def _ask_once(tool, prompt, model, timeout):
    exe = locate(tool)
    if not exe:
        raise RuntimeError(f"{tool} chưa được cài. Cài bằng: {INSTALL[tool]}")
    work = tempfile.mkdtemp(prefix="ai-work-")  # thư mục rỗng: AI không thấy file nào của người dùng
    reply_file = os.path.join(work, "reply.txt")
    try:
        if tool == "claude":
            args = ["-p", "--output-format", "json", "--tools", "", "--no-session-persistence", "--safe-mode"]
        elif tool == "codex":
            args = ["exec", "--skip-git-repo-check", "--sandbox", "read-only", "--ephemeral",
                    "--color", "never", "-o", reply_file]
        else:
            args = ["-p", "Answer the request above.", "-o", "json", "--approval-mode", "plan", "--skip-trust"]
        if model:
            args += ["--model", model]
        if tool == "codex":
            args.append("-")  # đọc câu hỏi từ stdin
        try:
            out = _run(exe, args, stdin=ONLY_THIS + prompt, cwd=work, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"{tool} trả lời quá lâu") from None
        if tool == "claude":
            try:
                data = json.loads(out.stdout)
            except ValueError:
                raise RuntimeError(f"{tool}: {_error_line(out.stderr or out.stdout)}") from None
            if data.get("is_error"):
                raise RuntimeError(f"{tool}: {data.get('result')}")
            return data["result"]
        if tool == "codex":
            if os.path.isfile(reply_file):
                with open(reply_file, encoding="utf-8") as f:
                    text = f.read()
                if text.strip():
                    return text
            raise RuntimeError(f"{tool}: {_error_line(out.stderr or out.stdout)}")
        start = out.stdout.find("{")
        try:
            data = json.loads(out.stdout[start:]) if start >= 0 else {}
        except ValueError:
            data = {}
        if isinstance(data.get("error"), dict):
            raise RuntimeError(f"{tool}: {data['error'].get('message')}")
        if not data.get("response"):
            raise RuntimeError(f"{tool}: {_error_line(out.stderr or out.stdout)}")
        return data["response"]
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _codex_cached_models():
    try:
        with open(os.path.expanduser("~/.codex/models_cache.json"), encoding="utf-8") as f:
            models = json.load(f).get("models", [])
    except (OSError, ValueError):
        return []
    slugs = [(m.get("visibility") != "list", m["slug"]) for m in models if m.get("slug")]
    slugs.reverse()  # danh sách mới nhất trước; Codex cũ từ chối mô hình quá mới, nên thử cũ trước
    slugs.sort(key=lambda item: item[0])  # mô hình được liệt kê trước
    return [slug for _, slug in slugs]


def ask(tool, prompt, model="", timeout=180):
    """Trả về câu trả lời dạng chữ. Mô hình bị tài khoản từ chối thì tự thử mô hình khác."""
    candidates = []
    # Mô hình người dùng chọn trước, rồi mô hình đã chạy được, rồi mặc định.
    # (Ứng dụng thật nên lưu _WORKING_MODEL vào file cấu hình để lần sau dùng luôn.)
    for m in [model or None, _WORKING_MODEL.get(tool, None), ""] + (_codex_cached_models()[:16] if tool == "codex" else []):
        if m is not None and m not in candidates:
            candidates.append(m)
    last = f"{tool} không trả lời được"
    for candidate in candidates:
        try:
            text = _ask_once(tool, prompt, candidate, timeout)
        except RuntimeError as error:
            if _refused_model(str(error)):
                last = str(error)
                continue
            low = str(error).lower()
            if any(k in low for k in ("401", "unauthorized", "not logged in", "not signed in")):
                raise RuntimeError(f"{error}\n-> Chưa đăng nhập? Chạy: {LOGIN[tool]}") from None
            raise
        _WORKING_MODEL[tool] = candidate
        return text
    raise RuntimeError(last)


if __name__ == "__main__":
    # Windows console mặc định không in được tiếng Việt: chuyển sang UTF-8.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) >= 2 and sys.argv[1] == "status":
        for t in TOOLS:
            state = {True: "đã đăng nhập", False: "chưa đăng nhập", None: "chưa rõ"}[signed_in(t)]
            print(f"{t}: {'đã cài' if locate(t) else 'chưa cài'}, {state if locate(t) else '-'}")
    elif len(sys.argv) >= 3 and sys.argv[1] in TOOLS:
        print(ask(sys.argv[1], sys.argv[2], *sys.argv[3:4]))
    else:
        print(__doc__)
