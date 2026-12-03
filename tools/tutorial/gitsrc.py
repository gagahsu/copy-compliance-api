"""從 git 的各章 commit 取出程式碼，讓每一章的教材都對應「那一章完成時」的檔案內容。"""
import pathlib as _pl
HERE = _pl.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import base64
import io
import re
import subprocess

from common import code, box

API = str(ROOT)
WEB = str(ROOT.parent / "copy-compliance-web")
J = "src/main/java/com/example/copycompliance"
T = "src/test/java/com/example/copycompliance"
SHOTS = str(HERE / "shots") + "/"

COMMENT = {"java": "//", "typescript": "//", "scss": "//", "groovy": "//", "yaml": "#", "ini": "#",
           "sql": "--", "xml": None, "json": None, "plaintext": None}


def _git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


class Snap:
    """某個 repo 在某一章 commit 的快照"""

    def __init__(self, repo, subject_prefix):
        self.repo = repo
        log = _git(repo, "log", "--format=%h\t%s")
        matches = [line.split("\t")[0] for line in log.splitlines() if line.split("\t", 1)[1].startswith(subject_prefix)]
        if len(matches) != 1:
            raise ValueError(f"找不到唯一的 commit：{subject_prefix} → {matches}")
        self.rev = matches[0]

    def text(self, path):
        return _git(self.repo, "show", f"{self.rev}:{path}")

    def f(self, path, lang, note=None, transform=None):
        """整個檔案"""
        content = self.text(path)
        if transform:
            content = transform(content)
        label = path if not note else f"{path}（{note}）"
        return code(content, lang, path=label)

    def add(self, path, lang, note="加入"):
        """這一章在這個檔案「新增」的內容（只列出新增的行，多段之間用 …… 隔開）"""
        diff = _git(self.repo, "diff", "-U0", f"{self.rev}~1", self.rev, "--", path)
        hunks, current = [], []
        for line in diff.splitlines():
            if line.startswith("@@"):
                if current:
                    hunks.append(current)
                current = []
            elif line.startswith("+") and not line.startswith("+++"):
                current.append(line[1:])
        if current:
            hunks.append(current)
        mark = COMMENT.get(lang)
        sep = f"\n{mark} ……\n" if mark else "\n……\n"
        body = sep.join("\n".join(h) for h in hunks)
        return code(body, lang, path=f"{path}（{note}）")


def shot(name, caption, width=1100, alt=None):
    """把截圖縮小、轉成 JPEG 後內嵌，網頁比較輕。alt 預設與說明文字相同"""
    from PIL import Image
    img = Image.open(SHOTS + name).convert("RGB")
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=82)
    uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    return (f'<figure class="shot"><img src="{uri}" alt="{alt or caption}" width="{img.width}" height="{img.height}">'
            f'<figcaption>{caption}</figcaption></figure>')


def check(html):
    return box("check", "檢查點", html)


def warn(html):
    return box("warn", "注意", html)


def strip_method(java, signature_fragment, import_line):
    """從 Java 原始碼移除一個方法（含上方註解與註解標記）與一行 import。給「前一章還沒有這個功能」時使用"""
    java = java.replace(import_line + "\n", "")
    lines = java.split("\n")
    idx = next(i for i, l in enumerate(lines) if signature_fragment in l)
    start = idx
    while start > 0 and (lines[start - 1].strip().startswith(("/**", "*", "@")) or lines[start - 1].strip() == "*/"):
        start -= 1
    depth, end = 0, idx
    for i in range(idx, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth == 0 and "{" in "".join(lines[idx:i + 1]):
            end = i
            break
    del lines[start:end + 2]  # 連同方法後面的空行
    return "\n".join(lines)
