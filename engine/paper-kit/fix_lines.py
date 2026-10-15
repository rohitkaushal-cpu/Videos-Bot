"""Pronunciation fixes after the transcription check: 'lagbhag' (slurred) -> 'kareeb', and a clearer 'Tenkasi'.
Prints the line numbers to redo per reel."""
import json
import pathlib

REELS = pathlib.Path(__file__).parent.parent
for name in ("paper-kodak", "paper-altman", "paper-deepseek", "paper-zoho"):
    p = REELS / name / "lines.json"; L = json.load(open(p, encoding="utf-8")); redo = []
    for i, row in enumerate(L):
        old = list(row)
        row[1] = row[1].replace("लगभग", "करीब"); row[2] = row[2].replace("lagbhag", "kareeb")
        if name == "paper-zoho" and i == 2:
            row[1] = row[1].replace("तेनकासी", "टेन-कासी")
        if row != old: redo.append(i)
    open(p, "w", encoding="utf-8").write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in L) + "\n]\n")
    print(name, ",".join(map(str, redo)))
k = REELS / "paper-kodak" / "story.js"; s = k.read_text(encoding="utf-8"); k.write_text(s.replace("'lagbhag 4 kg'", "'kareeb 4 kg'"), encoding="utf-8")
