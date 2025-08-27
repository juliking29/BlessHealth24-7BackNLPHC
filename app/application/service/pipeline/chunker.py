import nltk
from lxml import etree

GRAMMAR_BY_SECTION = {
    "Exploracion": r"XNP: {<NOUN|PROPN>+<ADJ>*}",
    "Antecedentes": r"XNP: {<NOUN|PROPN>+<ADJ>*}",
    "Diagnostico": r"XNP: {<NOUN|PROPN>+<ADJ>*}",
    "Tratamiento": r"XNP: {<NOUN|PROPN>+<ADJ>*}",
}
DEFAULT_GRAM = r"XNP: {<NOUN|PROPN>+<ADJ>*}"

class Chunker:
    def apply(self, struct_xml: etree._Element) -> etree._Element:
        for section in struct_xml.findall(".//section"):
            grammar = GRAMMAR_BY_SECTION.get(section.get("sec_name"), DEFAULT_GRAM)
            cp = nltk.RegexpParser(grammar)
            for line in section.findall(".//line"):
                sent = [(t.text, t.get("pos", "X")) for t in line.findall("./token")]
                if not sent:
                    continue
                tree = cp.parse(sent)
                for subtree in tree.subtrees(lambda s: s.label() == "XNP"):
                    chunk = etree.SubElement(line, "chunk")
                    for word, pos in subtree.leaves():
                        tk = etree.SubElement(chunk, "token")
                        tk.text = word; tk.set("pos", pos)
        return struct_xml
