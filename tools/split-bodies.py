import json
import pathlib

d = json.loads(pathlib.Path(r"D:\project\block-puzzle\tools\level-pages.json").read_text(encoding="utf-8"))
out = pathlib.Path(r"D:\project\block-puzzle\tools\pages")
out.mkdir(exist_ok=True)
manifest = []
for p in d["pages"]:
    name = p["path"].strip("/").replace("/", "-")
    (out / f"{name}.md").write_text(p["body"], encoding="utf-8")
    manifest.append(
        {
            "path": p["path"],
            "title": p["title"],
            "description": p["description"],
            "faq": p["content"]["faq"],
            "body": str(out / f"{name}.md"),
        }
    )
pathlib.Path(r"D:\project\block-puzzle\tools\manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(len(manifest))
