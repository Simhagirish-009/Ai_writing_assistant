"""Output formatting: markdown, plain text, HTML, or JSON."""
import html
import json
import re

FORMATS = ("markdown", "text", "html", "json")
EXTENSIONS = {"markdown": ".md", "text": ".txt", "html": ".html", "json": ".json"}


def to_text(md: str) -> str:
    """Strip common Markdown syntax for plain-text output."""
    out = re.sub(r"```[a-zA-Z]*\n?", "", md)          # code fences
    out = re.sub(r"^#{1,6}[ \t]*", "", out, flags=re.M)   # headings
    out = re.sub(r"(\*\*|__)(.*?)\1", r"\2", out)      # bold
    out = re.sub(r"(?<!\*)\*(?!\s)(.*?)\*(?!\*)", r"\1", out)  # italic
    out = re.sub(r"`([^`]*)`", r"\1", out)             # inline code
    out = re.sub(r"^[ \t]*[-*][ \t]+", "- ", out, flags=re.M)  # bullets
    return out.strip()


def _inline(s: str) -> str:
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\s)(.+?)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def to_html(md: str, title: str = "Document") -> str:
    """Tiny Markdown-to-HTML converter (headings, lists, code, paragraphs)."""
    body, para, in_code, list_tag = [], [], False, None

    def flush_para():
        if para:
            body.append(f"<p>{_inline(' '.join(para))}</p>")
            para.clear()

    def close_list():
        nonlocal list_tag
        if list_tag:
            body.append(f"</{list_tag}>")
            list_tag = None

    for line in md.splitlines():
        if line.strip().startswith("```"):
            flush_para(); close_list()
            body.append("</pre>" if in_code else "<pre>")
            in_code = not in_code
            continue
        if in_code:
            body.append(html.escape(line))
            continue
        h = re.match(r"^(#{1,6})\s+(.*)", line)
        ul = re.match(r"^\s*[-*]\s+(.*)", line)
        ol = re.match(r"^\s*\d+[.)]\s+(.*)", line)
        if h:
            flush_para(); close_list()
            n = len(h.group(1))
            body.append(f"<h{n}>{_inline(h.group(2))}</h{n}>")
        elif ul or ol:
            flush_para()
            tag = "ul" if ul else "ol"
            if list_tag != tag:
                close_list()
                body.append(f"<{tag}>")
                list_tag = tag
            body.append(f"<li>{_inline((ul or ol).group(1))}</li>")
        elif not line.strip():
            flush_para(); close_list()
        else:
            close_list()
            para.append(line.strip())
    flush_para(); close_list()
    if in_code:
        body.append("</pre>")

    return (
        "<!DOCTYPE html>\n<html><head><meta charset='utf-8'>"
        f"<title>{html.escape(title)}</title></head>\n<body>\n"
        + "\n".join(body) + "\n</body></html>"
    )


def render(text: str, fmt: str, meta: dict) -> str:
    """Convert the model's Markdown reply into the requested format."""
    if fmt == "markdown":
        return text.strip()
    if fmt == "text":
        return to_text(text)
    if fmt == "html":
        return to_html(text, title=meta.get("template", "Document"))
    if fmt == "json":
        payload = dict(meta)
        payload["word_count"] = len(text.split())
        payload["output"] = text.strip()
        return json.dumps(payload, indent=2, ensure_ascii=False)
    raise ValueError(f"Unknown format: {fmt}")