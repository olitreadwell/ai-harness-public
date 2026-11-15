#!/usr/bin/env python3
import re
import sys

SENT_END = ('.', '?', '!')
ABBREV_SRC = (r'(?:e\.g|i\.e|etc|vs|al|no|fig|vol|pp|cf|ca|approx|dept|est|min|max|avg|ref|sec|ch|ed|rev|trans|inc|ltd|co|corp|st|ave|rd|blvd|dr|mr|mrs|ms|prof|gen|col|sgt|capt|lt|cmdr|adm|hon|sen|rep|gov|pres|supt|det|jr|sr|jan|feb|mar|apr|aug|sept|sep|oct|nov|dec|mon|tue|wed|thu|fri|sat|sun|u\.s|u\.k|et al|p|pp|v)')
ABBREV_END = re.compile(r"(?<![A-Za-z])" + ABBREV_SRC + r"\.$", re.IGNORECASE)

def _is_blank(s): return s.strip() == ''
def _is_fence(s): return s.strip().startswith('```') or s.strip().startswith('~~~')
def _is_comment_open(s): return s.strip().startswith('<!--')
def _is_heading(s): return s.strip().startswith('#')
def _is_hr(s): return s.strip() in ('---', '***', '___')
def _is_table(s): return s.strip().startswith('|')
def _is_quote(s): return s.strip().startswith('>')
def _is_list_item(s): return bool(re.match(r'^[-*+]\s', s.strip())) or bool(re.match(r'^\d+[.)]\s', s.strip()))
def _is_struct(s): return _is_heading(s) or _is_hr(s) or _is_table(s) or _is_quote(s)

def ends_sentence(text):
    t = text.rstrip()
    if not t or t[-1] not in SENT_END:
        return False
    if ABBREV_END.search(t):
        return False
    return True

def split_sentences(text):
    parts = []
    buf = ''
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        buf += ch
        if ch in SENT_END:
            if ABBREV_END.search(buf):
                i += 1
                continue
            j = i + 1
            while j < n and text[j] in '"\'`)]':
                j += 1
            if j < n and text[j].isspace():
                k = j + 1
                while k < n and text[k].isspace():
                    k += 1
                if k < n and (text[k].isupper() or text[k] == '`'):
                    parts.append(buf.strip())
                    buf = ''
                    i = k
                    continue
        i += 1
    if buf.strip():
        parts.append(buf.strip())
    result = []
    for part in parts:
        if result and len(part.split()) < 3:
            result[-1] = result[-1] + ' ' + part
        else:
            result.append(part)
    return result

def unwrap(text):
    text = text.replace('\r\n', '\n')
    lines = text.split('\n')
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        if _is_blank(line):
            i += 1
            continue
        if _is_fence(stripped):
            fence = stripped[:3]
            block = [line]
            i += 1
            while i < n and not lines[i].strip().startswith(fence):
                block.append(lines[i])
                i += 1
            if i < n:
                block.append(lines[i])
                i += 1
            blocks.append(('code', block))
            continue
        if _is_comment_open(stripped):
            block = [line]
            i += 1
            while i < n and '-->' not in lines[i]:
                block.append(lines[i])
                i += 1
            if i < n:
                block.append(lines[i])
                i += 1
            blocks.append(('comment', block))
            continue
        if _is_struct(stripped):
            blocks.append(('struct', [line]))
            i += 1
            continue
        if _is_list_item(stripped):
            block = [line]
            i += 1
            while i < n:
                s = lines[i].strip()
                if _is_blank(lines[i]) or _is_struct(s) or _is_fence(s) or _is_comment_open(s):
                    break
                if _is_list_item(s):
                    block.append(lines[i])
                    i += 1
                    continue
                if not lines[i][:1].isspace():
                    break
                block.append(lines[i])
                i += 1
            blocks.append(('list', block))
            continue
        block = [line]
        i += 1
        while i < n:
            s = lines[i].strip()
            if _is_blank(lines[i]) or _is_struct(s) or _is_fence(s) or _is_comment_open(s) or _is_list_item(s):
                break
            if ends_sentence(block[-1].rstrip()):
                break
            block.append(lines[i])
            i += 1
        joined = ' '.join(l.strip() for l in block)
        for sent in split_sentences(joined):
            blocks.append(('prose', [sent]))
        continue

    out = []
    for idx, (kind, block) in enumerate(blocks):
        if idx > 0:
            out.append('')
        if kind == 'prose':
            out.append(block[0])
        elif kind == 'list':
            cur = None
            for l in block:
                s = l.strip()
                if _is_list_item(s):
                    if cur is not None:
                        out.append(cur)
                    cur = l.rstrip()
                else:
                    cur = (cur + ' ' + s) if cur else s
            if cur is not None:
                out.append(cur)
        elif kind == 'code':
            out.extend(block)
        elif kind == 'comment':
            out.extend(l.rstrip() for l in block)
        else:
            out.append(block[0].rstrip())
    return '\n'.join(out) + '\n'

if __name__ == '__main__':
    sys.stdout.write(unwrap(sys.stdin.read()))
