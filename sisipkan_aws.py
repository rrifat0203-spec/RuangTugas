"""Sisipkan bukti AWS yang sudah disamarkan, tanpa mengubah berkas awal."""
from pathlib import Path
import sys
import fitz

if len(sys.argv) != 3:
    sys.exit("python sisipkan_aws.py Tugas_9_RuangTugas.pdf bukti.png")
src, image = map(Path, sys.argv[1:])
dest = src.with_name(src.stem + "_AWS.pdf")
if dest.exists():
    sys.exit("Berkas tujuan sudah ada. Pindahkan dahulu agar tidak tertimpa.")
with fitz.open(src) as doc:
    page = doc[3]
    if "Bukti pembuatan akun AWS" not in page.get_text():
        sys.exit("Periksa kembali halaman 4.")
    page.add_redact_annot((50,412,545,716),fill=(1,1,1))
    page.apply_redactions()
    page.insert_image((53,415,542,713),filename=str(image),keep_proportion=True)
    doc.save(dest,garbage=4,deflate=True)
print(dest)
