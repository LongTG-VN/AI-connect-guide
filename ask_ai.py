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
