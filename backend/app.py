import os
import secrets
from threading import RLock
from itertools import count
from typing import Literal
from pathlib import Path

import uvicorn
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

load_dotenv(Path(__file__).with_name(".env"))
keys = {os.environ["TOKEN_A"]: "Tim A", os.environ["TOKEN_B"]: "Tim B"}
if len(keys) != 2 or any(len(k) < 24 or not k.isascii() for k in keys):
    raise ValueError("Gunakan dua token ASCII unik minimal 24 karakter.")
app = FastAPI(title="RuangTugas")
app.add_middleware(CORSMiddleware, allow_origins=[os.environ["WEB_ORIGIN"]],
                   allow_methods=["GET", "POST", "PATCH", "DELETE"],
                   allow_headers=["Authorization", "Content-Type"])


def team(authorization: str = Header(default="")):
    for token, name in keys.items():
        if secrets.compare_digest(authorization.encode(), ("Bearer " + token).encode()):
            return name
    raise HTTPException(401, "Token tim tidak valid")


# Satu proses. ID tidak dipakai ulang saat pengguna menghapus entitas.
lock = RLock()
ids = count(10)
store = {
    "Tim A": {"projects": {1: {"title": "Praktikum Awan"}},
              "members": {2: {"title": "Nadia"}, 3: {"title": "Raka"}},
              "tasks": {}},
    "Tim B": {"projects": {4: {"title": "Dokumentasi SaaS"}},
              "members": {5: {"title": "Ayu"}}, "tasks": {}}
}
Kind = Literal["tasks", "projects", "members"]


class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    title: str | None = Field(None, min_length=1, max_length=120)
    done: bool = Field(False, strict=True)
    project_id: int | None = Field(None, strict=True, gt=0)
    member_id: int | None = Field(None, strict=True, gt=0)


def validate(space, kind, data, old=None):
    changes = data.model_dump(exclude_unset=True)
    if not changes or (kind != "tasks" and changes.keys() - {"title"}):
        raise HTTPException(422, "Kolom tidak sesuai dengan entitas.")
    row = dict(old or ({"done": False, "project_id": None, "member_id": None}
                       if kind == "tasks" else {}))
    row.update(changes)
    if not row.get("title"):
        raise HTTPException(422, "Nama atau judul wajib diisi.")
    for field, target in (("project_id", "projects"), ("member_id", "members")):
        if row.get(field) is not None and row[field] not in space[target]:
            raise HTTPException(422, "Proyek atau anggota tidak tersedia di tim ini.")
    return row


def show(space, kind, item):
    if item not in space[kind]:
        raise HTTPException(404, "Data tidak ditemukan.")
    row = dict(space[kind][item], id=item)
    if kind == "tasks":
        for key in ("project", "member"):
            row[key] = space[key+"s"].get(row[key+"_id"], {}).get("title")
    return row


@app.get("/{kind}")
def listing(kind: Kind, t=Depends(team)):
    with lock:
        space = store[t]
        return {"team": t, "items": [show(space, kind, n) for n in reversed(space[kind])]}


@app.get("/{kind}/{item}")
def detail(kind: Kind, item: int, t=Depends(team)):
    with lock:
        return show(store[t], kind, item)


@app.post("/{kind}", status_code=201)
def create(kind: Kind, data: Input, t=Depends(team)):
    with lock:
        space = store[t]
        row = validate(space, kind, data)
        item = next(ids)
        space[kind][item] = row
        return show(space, kind, item)


@app.patch("/{kind}/{item}")
def edit(kind: Kind, item: int, data: Input, t=Depends(team)):
    with lock:
        space = store[t]
        show(space, kind, item)
        space[kind][item] = validate(space, kind, data, space[kind][item])
        return show(space, kind, item)


@app.delete("/{kind}/{item}", status_code=204)
def remove(kind: Kind, item: int, t=Depends(team)):
    with lock:
        space = store[t]
        show(space, kind, item)
        if kind != "tasks" and any(row[kind[:-1]+"_id"] == item for row in space["tasks"].values()):
            raise HTTPException(409, "Masih digunakan. Lepaskan kaitan pada tugas terlebih dahulu.")
        del space[kind][item]
        return Response(status_code=204)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ["API_PORT"]))
