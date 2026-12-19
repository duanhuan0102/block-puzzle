import json
import pathlib

d = json.loads(pathlib.Path(r"D:\project\block-puzzle\tools\level-pages.json").read_text(encoding="utf-8"))
out = pathlib.Path(r"D:\project\block-puzzle\tools\pages")
out.mkdir(exist_ok=True)
for p in d["pages"]:
    name = p["path"].strip("/").replace("/", "-") + ".json"
    (out / name).write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
print(len(list(out.glob("*.json"))))
