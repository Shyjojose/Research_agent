#!/usr/bin/env python3
"""Collect markdown files and render a combined markdown and HTML report.

Usage:
  python3 scripts/collect_markdown.py --out output/combined

By default searches repository recursively for .md files excluding common meta folders.
"""
import argparse
import io
import os
from pathlib import Path
import fnmatch

try:
    import markdown
except Exception:
    print("Missing dependency: run `pip install -r requirements.txt`")
    raise

EXCLUDE_DIRS = {".git", ".github", ".venv", "venv", "__pycache__"}


def find_markdown(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        # prune excluded dirs
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for name in filenames:
            if name.lower().endswith('.md'):
                yield Path(dirpath) / name


def collect(sources):
    files = []
    for src in sources:
        p = Path(src)
        if p.is_file() and p.suffix == '.md':
            files.append(p)
        elif p.is_dir():
            files.extend(sorted(find_markdown(p)))
        else:
            # try glob
            files.extend(sorted(Path('.').glob(src)))
    # dedupe while preserving order
    seen = set()
    out = []
    for f in files:
        rp = f.resolve()
        if rp not in seen:
            seen.add(rp)
            out.append(f)
    return out


def render_html(md_text: str, template_path: Path = None):
    html_body = markdown.markdown(md_text, extensions=['extra', 'toc'])
    if template_path and template_path.exists():
        tpl = template_path.read_text(encoding='utf8')
        return tpl.replace("{{content}}", html_body)
    return f"<html><body>{html_body}</body></html>"


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--src', action='append', help='Source folder or glob (repeatable)', default=['.'])
    p.add_argument('--out', help='Output prefix (without extension)', default='output/combined')
    p.add_argument('--template', help='HTML template path', default='templates/aggregate.html')
    args = p.parse_args()

    files = collect(args.src)
    if not files:
        print('No markdown files found for sources:', args.src)
        return 2

    out_md = io.StringIO()
    for f in files:
        rel = os.path.relpath(f, Path('.'))
        out_md.write(f"# Source: {rel}\n\n")
        out_md.write(f.read_text(encoding='utf8'))
        out_md.write('\n\n---\n\n')

    out_prefix = Path(args.out)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    md_path = out_prefix.with_suffix('.md')
    html_path = out_prefix.with_suffix('.html')

    md_text = out_md.getvalue()
    md_path.write_text(md_text, encoding='utf8')
    print('Wrote combined markdown to', md_path)

    html = render_html(md_text, Path(args.template))
    html_path.write_text(html, encoding='utf8')
    print('Wrote combined HTML to', html_path)


if __name__ == '__main__':
    raise SystemExit(main())
