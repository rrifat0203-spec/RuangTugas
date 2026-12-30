from pathlib import Path
from secrets import token_urlsafe

root = Path(__file__).resolve().parent
for folder in (root, root.parent / "frontend"):
    path = folder / ".env"
    if path.exists():
        print("Konfigurasi lama dipertahankan:", folder.name)
        continue
    text = (folder / ".env.example").read_text()
    for key in ("TOKEN_A=", "TOKEN_B="):
        text = text.replace(key, key + token_urlsafe(32))
    with path.open("x") as f:
        f.write(text)
    print("Konfigurasi dibuat:", folder.name)
