#!/usr/bin/env python3
"""Save the attachments of the emails whose subject contains every given word, straight from a PST
(the JSONL corpus holds only their names and sizes). Needs libpff-python: run with the repo .venv.

Usage: .venv/Scripts/python att.py maildata/<name>.pst OUTDIR word [word ...] [--folder TEXT] [--date YYYY-MM-DD]
  --folder TEXT   only folders whose path contains TEXT (e.g. "Sent Items"): much faster on a full export
  --date PREFIX   only emails whose delivery/submit date (UTC) starts with PREFIX (2026-07, 2026-07-06)
Words are matched case-insensitively. Inline pictures (image001.png ...) are skipped. Each file is
saved as OUTDIR/<date>_<original name>; nothing is overwritten (a counter is added). Find the email
first with q.py, then give this script the PST that holds it: a delta PST holds only its own days."""
import re, sys
from pathlib import Path

try:
    import pypff
except ImportError:
    sys.exit('pypff missing: run with .venv/Scripts/python (pip install libpff-python)')

INLINE = re.compile(r'^image\d+\.(png|jpe?g|gif|emz|wmz)$', re.I)

def walk(fo, path=''):
    p = f'{path}/{fo.name or ""}'.strip('/')
    if fo.number_of_sub_messages: yield fo, p
    for i in range(fo.number_of_sub_folders):
        yield from walk(fo.get_sub_folder(i), p)

def main(pst, outdir, words, folder, date):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    f = pypff.file(); f.open(str(Path(pst))); hits = saved = 0   # libpff refuses forward slashes on Windows
    for fo, path in walk(f.get_root_folder()):
        if folder and folder.lower() not in path.lower(): continue
        for i in range(fo.number_of_sub_messages):
            try:
                m = fo.get_sub_message(i); subj = str(m.subject or '')
                if not all(w in subj.lower() for w in words): continue
                dt = m.delivery_time or m.client_submit_time or m.creation_time
                day = dt.strftime('%Y-%m-%d') if dt else ''
                if date and not day.startswith(date): continue
                hits += 1
                print(f'{day} | {path} | {subj} | {m.number_of_attachments} attachment(s)')
                for k in range(m.number_of_attachments):
                    a = m.get_attachment(k)
                    name = a.long_filename or a.name or f'attachment{k}'
                    if INLINE.match(name): continue
                    name = re.sub(r'[<>:"/\\|?*]', '_', name)
                    dest = out / f'{day}_{name}'; n = 1
                    while dest.exists(): dest = out / f'{day}_{n}_{name}'; n += 1
                    try:
                        dest.write_bytes(a.read_buffer(a.size)); saved += 1
                        print(f'    saved {dest}  ({a.size} bytes)')
                    except Exception as e:      # an attached email (method 5) has no byte stream
                        print(f'    !! {name}: {type(e).__name__}: {e}')
            except Exception as e:
                print(f'!! {path} #{i}: {type(e).__name__}: {e}', file=sys.stderr)
    print(f'{hits} email(s), {saved} file(s) saved in {out}')

if __name__ == '__main__':
    a = sys.argv[1:]; folder = date = None
    for flag in ('--folder', '--date'):
        if flag in a:
            i = a.index(flag); v = a[i + 1]; del a[i:i + 2]
            if flag == '--folder': folder = v
            else: date = v
    if len(a) < 3: sys.exit(__doc__)
    sys.stdout.reconfigure(encoding='utf-8')
    main(a[0], a[1], [w.lower() for w in a[2:]], folder, date)
