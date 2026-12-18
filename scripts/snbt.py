import re

class SnbtParser:
    def __init__(self, text):
        self.s = text
        self.i = 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in ' \t\r\n':
            self.i += 1

    def parse(self):
        self.ws()
        v = self.value()
        return v

    def value(self):
        self.ws()
        c = self.s[self.i]
        if c == '{':
            return self.compound()
        if c == '[':
            return self.list()
        if c == '"' or c == "'":
            return self.quoted()
        return self.token()

    def compound(self):
        assert self.s[self.i] == '{'
        self.i += 1
        d = {}
        while True:
            self.ws()
            if self.s[self.i] == '}':
                self.i += 1
                return d
            if self.s[self.i] in '"\'':
                k = self.quoted()
            else:
                k = self.key_token()
            self.ws()
            assert self.s[self.i] == ':', (self.s[self.i:self.i+30])
            self.i += 1
            v = self.value()
            d[k] = v
            self.ws()
            if self.s[self.i] == ',':
                self.i += 1
            elif self.s[self.i] == '}':
                self.i += 1
                return d
            else:
                raise ValueError('expected , or } at ' + self.s[self.i:self.i+30])

    def list(self):
        assert self.s[self.i] == '['
        self.i += 1
        arr = []
        while True:
            self.ws()
            if self.s[self.i] == ']':
                self.i += 1
                return arr
            arr.append(self.value())
            self.ws()
            if self.s[self.i] == ',':
                self.i += 1
            elif self.s[self.i] == ']':
                self.i += 1
                return arr
            else:
                raise ValueError('expected , or ] at ' + self.s[self.i:self.i+30])

    def quoted(self):
        q = self.s[self.i]
        self.i += 1
        out = []
        while self.s[self.i] != q:
            c = self.s[self.i]
            if c == '\\' and self.i + 1 < len(self.s):
                self.i += 1
                e = self.s[self.i]
                out.append({'n': '\n', 't': '\t', '"': '"', "'": "'", '\\': '\\'}.get(e, e))
            else:
                out.append(c)
            self.i += 1
        self.i += 1
        return ''.join(out)

    def key_token(self, stop_chars=' \t\r\n:'):
        start = self.i
        while self.i < len(self.s) and self.s[self.i] not in stop_chars:
            self.i += 1
        return self.s[start:self.i]

    def token(self):
        start = self.i
        # stop at delimiters at top nesting level
        while self.i < len(self.s) and self.s[self.i] not in ',}]':
            self.i += 1
        raw = self.s[start:self.i].strip()
        return parse_scalar(raw)

def parse_scalar(raw):
    if raw == 'true': return True
    if raw == 'false': return False
    m = re.fullmatch(r'([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)([bBsSlLfFdD])?', raw)
    if m:
        num = m.group(1)
        suffix = (m.group(2) or '').lower()
        if '.' in num or suffix in ('f', 'd'):
            return float(num)
        return int(num)
    # unquoted string
    return raw

def parse_data_output(text):
    marker = 'has the following block data:'
    pos = text.find(marker)
    if pos != -1:
        text = text[pos + len(marker):].strip()
    return SnbtParser(text).parse()

def parse_chest(text):
    root = parse_data_output(text)
    items = root.get('Items', [])
    slots = {}
    for entry in items:
        slot = entry.get('Slot', entry.get('slot'))
        if isinstance(slot, int):
            slots[slot] = entry
    return root, slots

def item_id(entry):
    return entry.get('id')

def item_count(entry):
    # Minecraft 26.1 omits the count field when the count is the default value of 1.
    return entry.get('count', entry.get('Count', 1))

def modern_container(entry):
    """Returns dict slot->item stack for a modern shulker item entry."""
    comps = entry.get('components', {})
    cont = comps.get('minecraft:container', []) if isinstance(comps, dict) else []
    out = {}
    for e in cont:
        slot = e.get('slot')
        it = e.get('item')
        if slot is not None and it is not None:
            out[slot] = it
    return out

def legacy_container(entry):
    """Returns dict slot->item stack for a legacy shulker item entry."""
    tag = entry.get('tag', {})
    be = tag.get('BlockEntityTag', {}) if isinstance(tag, dict) else {}
    items = be.get('Items', []) if isinstance(be, dict) else []
    out = {}
    for e in items:
        slot = e.get('Slot', e.get('slot'))
        if slot is not None:
            out[slot] = e
    return out
