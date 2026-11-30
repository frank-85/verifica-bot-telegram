"""Titolo, descrizione, anteprima social e favicon (30/11/2026)."""
import html
import re
import struct
import sys
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

import costruisci_app  # noqa: E402

BASE = "https://frank-85.github.io/verifica-bot-telegram/"


@pytest.fixture(scope="module", params=["index.html", "privacy.html"])
def testa(request, tmp_path_factory):
    if request.param == "index.html":
        testo = costruisci_app.costruisci(KIT, tmp_path_factory.mktemp("app") / "x.html", numero_test=1).read_text(encoding="utf-8")
    else:
        testo = (KIT / request.param).read_text(encoding="utf-8")
    return request.param, testo[:testo.index("</head>")]


def _meta(testo):
    return {n: html.unescape(c) for n, c in re.findall(r'<meta (?:name|property)="([^"]+)" content="([^"]*)">', testo)}


def test_titolo_e_descrizione(testa):
    _, t = testa
    titolo, m = re.search(r"<title>(.*?)</title>", t).group(1), _meta(t)
    assert 20 <= len(titolo) <= 60 and 120 <= len(m["description"]) <= 160
    assert m["og:title"] == titolo and m["og:description"] == m["description"]


def test_anteprima_social(testa):
    nome, t = testa
    m = _meta(t)
    assert m["og:url"] == BASE + ("" if nome == "index.html" else nome)
    assert m["og:image"] == BASE + "docs/immagini/anteprima-og.png"
    assert m["twitter:card"] == "summary_large_image" and m["og:image:alt"]
    dati = (KIT / "docs" / "immagini" / "anteprima-og.png").read_bytes()
    assert struct.unpack(">II", dati[16:24]) == (int(m["og:image:width"]), int(m["og:image:height"])) == (1200, 630)


def test_favicon_almeno_48(testa):
    assert '<link rel="icon" href="icone/icona-192.png" sizes="192x192" type="image/png">' in testa[1]
