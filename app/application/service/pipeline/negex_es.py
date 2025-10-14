from lxml import etree
import re
from pathlib import Path

class NegExES:
    """
    NegEx adaptado al español clínico.
    Marca negaciones en una ventana de contexto controlada,
    sin sobreafectar líneas completas.
    """

    def __init__(self, rules_dir: str):
        self.pre = self._load(Path(rules_dir, "neg-phrases.txt"))
        self.post = self._load(Path(rules_dir, "post-neg-phrases.txt"))
        self.pseudo = self._load(Path(rules_dir, "pseudo-neg-phrases.txt"))
        self.context_window = 6  # número de tokens afectados

    def _load(self, path: Path):
        return [l.strip().lower() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.exists() else []

    def apply(self, struct_xml: etree._Element) -> etree._Element:
        pre = [re.escape(p) for p in self.pre]
        post = [re.escape(p) for p in self.post]
        pseudo = [re.escape(p) for p in self.pseudo]

        for line in struct_xml.findall(".//line"):
            tokens = [t.text.lower() if t.text else "" for t in line.findall("./token")]
            joined = " ".join(tokens)

            # ignorar pseudo-negaciones
            if any(re.search(rf"\b{p}\b", joined) for p in pseudo):
                continue

            # pre-negaciones
            for pat in pre:
                m = re.search(rf"\b{pat}\b", joined)
                if m:
                    start = self._index(tokens, m.group().split()[0])
                    self._marcar(line, start + 1, "forward")
                    break

            # post-negaciones
            for pat in post:
                m = re.search(rf"\b{pat}\b", joined)
                if m:
                    end = self._index(tokens, m.group().split()[0])
                    self._marcar(line, end - 1, "backward")
                    break

        return struct_xml

    def _index(self, tokens, word):
        try:
            return tokens.index(word)
        except ValueError:
            return -1

    def _marcar(self, line, idx, dir="forward"):
        toks = line.findall("./token")
        n = len(toks)
        if dir == "forward":
            for i in range(idx, min(n, idx + self.context_window)):
                toks[i].set("neg", "1")
        else:
            for i in range(max(0, idx - self.context_window), idx):
                toks[i].set("neg", "1")
