import hashlib
import json
from pathlib import Path
import shutil
import tempfile

here = Path(__file__).resolve().parent
root = here.parent
for archive in json.loads((here / "archives.json").read_text(encoding="utf-8")):
    original = (root / archive["path"]).resolve()
    if not original.is_relative_to(root):
        raise SystemExit("恢复路径超出了仓库目录")
    if original.exists():
        with original.open("rb") as existing:
            if hashlib.file_digest(existing, "sha256").hexdigest() == archive["sha256"]:
                print("已恢复", archive["path"])
                continue
        raise SystemExit("已存在内容不同的文件 " + str(original))
    original.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=original.parent, prefix=".restore-", delete=False) as output:
        temp = Path(output.name)
        try:
            for name in archive["parts"]:
                if Path(name).name != name:
                    raise SystemExit("无效的分卷文件名")
                with (here / name).open("rb") as part:
                    shutil.copyfileobj(part, output)
        except BaseException:
            output.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        with temp.open("rb") as restored:
            digest = hashlib.file_digest(restored, "sha256").hexdigest()
        if digest != archive["sha256"] or temp.stat().st_size != archive["size"]:
            raise RuntimeError("校验失败 " + archive["path"])
        if original.exists():
            raise SystemExit("目标文件已存在 " + str(original))
        temp.rename(original)
        print("已恢复", archive["path"])
    finally:
        temp.unlink(missing_ok=True)
