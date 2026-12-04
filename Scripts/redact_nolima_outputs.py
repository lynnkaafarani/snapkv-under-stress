"""Remove NoLiMa's text from the printed outputs of the executed notebooks before publishing them.

NoLiMa (Adobe Research License) may be used for research but not redistributed. Some notebook cells printed parts of
it (the needle-set template, needle sentences, questions, example items). This script edits only the OUTPUTS of the
cells; the code cells are not changed. Every removed region is replaced by a one-line note.

    python analysis/redact_nolima_outputs.py notebooks/03_nolima_mistral.ipynb [...]

What is removed:
  1. the block printed between "example template:" and "books:" (NoLiMa's template, needle and questions);
  2. any output line that contains NoLiMa text (pattern below: its question phrasing, needle phrases, template keys);
  3. rich (HTML) table outputs containing such text (their plain-text version is kept, with the same lines removed).
After editing, the script checks that no pattern remains and that the code cells are byte-for-byte unchanged.
"""
import json
import re
import sys

NOTE = "[NoLiMa text removed from this output: Adobe Research License, not redistributed]\n"
PATTERN = re.compile(r"Which character|lives next to|lactose|\"needle\"|\"input_args\"|\"task_template\"|\"questions\"|"
                     r"\"tests\"|Return only the final answer|You will answer a question")


def join(v):
    return "".join(v) if isinstance(v, list) else v


def clean(text):
    out, skip, n = [], False, 0
    for line in text.splitlines(keepends=True):
        if line.startswith("example template:"):
            skip = True
        if skip and line.startswith("books:"):
            skip = False
        if skip or PATTERN.search(line):
            n += 1
            continue
        out.append(line)
    if n:
        out.append(NOTE)
    return "".join(out), n


def redact(path):
    nb = json.load(open(path))
    code_before = [join(c["source"]) for c in nb["cells"]]
    removed = 0
    for cell in nb["cells"]:
        for o in cell.get("outputs", []):
            if "text" in o:
                o["text"], n = clean(join(o["text"]))
                removed += n
            for k in list(o.get("data", {})):
                v = join(o["data"][k])
                if k.startswith("text/") and PATTERN.search(v):
                    if k == "text/plain":
                        o["data"][k], n = clean(v)
                        removed += n
                    else:
                        del o["data"][k]
                        removed += 1
    assert [join(c["source"]) for c in nb["cells"]] == code_before, "code cells changed"
    left = PATTERN.findall(json.dumps([c.get("outputs", []) for c in nb["cells"]]))
    assert not left, f"NoLiMa text still present: {left[:3]}"
    json.dump(nb, open(path, "w"), indent=1)
    print(f"{path}: removed {removed} output lines/blocks; code unchanged; no NoLiMa text left")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        redact(p)
