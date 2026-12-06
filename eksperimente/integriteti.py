"""Gjurmë të qëndrueshme edhe kur Git ndryshon LF/CRLF në skedarë tekst."""
import hashlib
from pathlib import Path


def gjurma(path):
    path=Path(path)
    payload=(path.read_bytes() if path.suffix.lower()=='.png'
             else path.read_text(encoding='utf-8-sig').encode('utf-8'))
    return hashlib.sha256(payload).hexdigest()


def burimet(root):
    root=Path(root)
    files=list(root.glob('*.py'))
    for folder in ('aplikacioni','eksperimente','testet'):
        files.extend((root/folder).glob('*.py'))
    return {p.relative_to(root).as_posix():gjurma(p) for p in sorted(files)}
