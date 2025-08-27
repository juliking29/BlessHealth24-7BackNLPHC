from lxml import etree
import re
from pathlib import Path

class NegExES:
    """
    Carga reglas NegEx-MES (ES). Si no existen, no rompe el pipeline.
    """
    def __init__(self, rules_dir: str):
        self.pre = self._load(Path(rules_dir, "neg-phrases.txt"))
        self.post = self._load(Path(rules_dir, "post-neg-phrases.txt"))
        self.pseudo = self._load(Path(rules_dir, "pseudo-neg-phrases.txt"))

    def _load(self, p: Path):
        if not p.exists():
            return []
        return [l.strip().lower() for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]

    def apply(self, struct_xml: etree._Element) -> etree._Element:
        pre = [re.escape(x) for x in self.pre]
        post = [re.escape(x) for x in self.post]
        pseudo = [re.escape(x) for x in self.pseudo]

        for line in struct_xml.findall(".//line"):
            text = " ".join([t.text or "" for t in line.findall("./token")]).lower()
            if any(re.search(rf"\b{p}\b", text) for p in pseudo):
                continue
            neg = any(re.search(rf"\b{p}\b", text) for p in pre + post)
            if neg:
                for t in line.findall("./token"):
                    t.set("neg", "1")
        return struct_xml
