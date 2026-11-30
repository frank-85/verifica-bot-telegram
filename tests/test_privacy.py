"""Pagina privacy.html: contenuti dell'art. 13 GDPR, nessuno script, link dall'app."""
import re
import sys
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

import costruisci_app  # noqa: E402

URL = "https://frank-85.github.io/verifica-bot-telegram/privacy.html"


@pytest.fixture(scope="module")
def pagina():
    return (KIT / "privacy.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("testo", [
    "Francesco Guerra", "franklast09v@gmail.com", "GitHub Pages", "jsDelivr", "Gmail", "Base giuridica",
    "Conservazione", "fuori dall'Unione europea", "processo decisionale automatizzato", "articoli 15-22",
    "revocarlo in qualsiasi momento", "garanteprivacy.it", "facoltativ"])
def test_contenuti(pagina, testo):
    assert testo in pagina


def test_pagina_statica(pagina):
    assert "<script" not in pagina and "DA COMPILARE" not in pagina
    assert not re.search(r'\bsrc="', pagina) and "default-src 'none'" in pagina


def test_link_dall_app(tmp_path):
    html = costruisci_app.costruisci(KIT, tmp_path / "x.html", numero_test=1).read_text(encoding="utf-8")
    piede = html[html.index('<footer class="piede">'):html.index("</footer>")]
    assert f'href="{URL}"' in piede  # assoluto: vale anche per il file scaricato e aperto offline
    assert f'URL_PRIVACY = "{URL}"' in html
    assert html.count("linkPrivacy()") == 3  # definizione, inizio di "Prova tu", caricamento screenshot


def test_conservazione_email_con_criterio_concreto(pagina):
    assert "12 mesi" not in pagina and "fino alla chiusura della richiesta" in pagina


def test_finalita_accanto_a_ogni_base_giuridica(pagina):
    assert pagina.count("<em>Finalità del trattamento:</em>") == pagina.count("<em>Base giuridica:</em>") == 3


def test_email_nel_footer(pagina):
    piede = pagina[pagina.index("<footer>"):]
    assert '<a href="mailto:franklast09v@gmail.com">franklast09v@gmail.com</a>' in piede


def test_copia_offline_comprende_la_privacy():
    assert '"./privacy.html"' in (KIT / "sw.js").read_text(encoding="utf-8")
