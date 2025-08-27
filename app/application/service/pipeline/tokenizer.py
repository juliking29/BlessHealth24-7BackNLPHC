import re
from lxml import etree

TOKEN_REGEX = re.compile(
    r"(\d{1,2}/\d{1,2}/\d{2,4})"           # fechas
    r"|([=:\*])"                            # símbolos
    r"|(\d+/\d+)"                           # fracciones
    r"|([+-]?\d+(?:[.,]\d+)*)"              # números
    r"|([A-Za-z]+(?:[-_'][A-Za-z]+)+)"      # compuestas
    r"|([^\s,()]+/[^\s,()]+)"               # mg/dL
    r"|(\w+)"                               # palabra
    r"|(\W)"                                # otros
)

class RegexTokenizer:
    def apply(self, struct_xml: etree._Element) -> etree._Element:
        for line in struct_xml.findall(".//line"):
            text = line.text or ""
            line.text = None
            for m in TOKEN_REGEX.finditer(text):
                tok = etree.SubElement(line, "token")
                tok.text = m.group(0)
        return struct_xml
