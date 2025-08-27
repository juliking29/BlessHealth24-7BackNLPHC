import nltk
from lxml import etree
from typing import List

class Segmenter:
    def __init__(self, medico_abbrev: List[str] | None = None):
        self.tokenizer = nltk.data.load('tokenizers/punkt/spanish.pickle')
        if medico_abbrev:
            for ab in medico_abbrev:
                self.tokenizer._params.abbrev_types.add(ab.lower())

    def apply(self, struct_xml: etree._Element) -> etree._Element:
        for section in struct_xml.findall(".//section"):
            text = (section.text or "").strip()
            section.text = None
            lines = etree.SubElement(section, "lines")
            for sent in self.tokenizer.tokenize(text):
                line = etree.SubElement(lines, "line")
                line.text = sent.strip()
        return struct_xml
