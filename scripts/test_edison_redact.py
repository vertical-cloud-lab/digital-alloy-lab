"""Tests for edison_redact.py: python scripts/test_edison_redact.py (or pytest). All values are made up."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edison_redact import redact_json_text, redact_text, scrub  # noqa: E402

E, P = "[email redacted]", "[phone redacted]"
REDACTED = [
    ("Corresponding author. E-mail: jane.doe@example.edu (J. Doe).", f"Corresponding author. E-mail: {E} (J. Doe)."),
    ("Tel.: +1 801 555 0123; fax: +1 801 555 0199", f"Tel.: {P}; fax: {P}"),
    ("Phone: (801) 555-0123", f"Phone: {P}"),
    ("(Tel: +1 801 555 0123)", f"(Tel: {P})"),
    ("Tel: +86-10-6278-5555", f"Tel: {P}"),
    ("Tel.: +49 (0)89 289 12345", f"Tel.: {P}"),
    ("Tel: 010-62785555", f"Tel: {P}"),
    ("main line 801-555-0123 today", f"main line {P} today"),
    ("contact SALES@EXAMPLE.COM.", f"contact {E}."),
    ("mailto:a.b@example.co.uk", E),
    ("E-mail: someone@ep.ch", f"E-mail: {E}"),  # "epfl" with the fl ligature from a PDF
    ("name [at] example.org", E),
    ("{a.one, b.two}@example.ca This work", f"{E} This work"),
    ("x: {a.one, b.two,   c. A column\n     d.three}@example.ca A", f"x: {E} A"),
    ("Contact E: s.smith@\n For further information", f"Contact E: {E}\n For further information"),
    ("GERMANY Phone +49 89 80\n", f"GERMANY Phone {P}\n"),
    ("Phone +49 89 800 1234-0 (0049898001234)", f"Phone {P} ({P})"),
    ("or call +44 (0) 12 between", f"or call {P} between"),
    ("x\\njohn@example.org", f"x\\n{E}"),
    ("Main Phone (//8015550123), Svc. (//1-801-555-0199)", f"Main Phone (//{P}), Svc. (//{P})"),
    ("[call](tel:+18015550123)", f"[call](tel:{P})"),
    ("j.doe@example.edu.EXPERIMENTAL PROCEDURE", f"{E}.EXPERIMENTAL PROCEDURE"),
]
KEPT = [
    "Smith J, Doe J, Lee K. Title. Acta Mater. 2020;185:1-10.",
    "Fe3O4@SiO2 core-shell and Ni@Pt.The particles",
    "https://doi.org/10.1016/j.actamat.2020.01.001 and doi:10.6028/nist.sp.800-171-2020",
    "ISBN 978-0-12-345678-9, ORCID 0000-0002-1825-0097, CAS 7440-50-8, pages 123-456, 2020-01-15",
    "pH 7.0, p 0.05 0.12 0.33 0.44, T: 300 400 500 K, +12.5 MPa, +0.5 V, heated to +1 200 C",
    "Online Research @\n Cardiff; Scholarship@UNLV. For; IIT@Polito, Torino; VITON@ C-10",
    "We call 2020 2021 2022 the window; sample 0012345 (00:00); 0091-3286/2020/$25.00 SPIE; ArXiv, 2201:001234-567890; exponents 1.E+05 and E+12; TL +200 1000 K",
    "Ph.D. thesis, Tel Aviv University; https://medium.com/@user/post; @article{smith2020,",
    "grant N00014-20-1-2345 and DE-AC02-05CH11231; arXiv:2301.12345; https://example.com/?id=801-555-0123",
]


def test_redacted():
    for text, want in REDACTED:
        assert redact_text(text) == want, text


def test_kept():
    for text in KEPT:
        assert redact_text(text) == text, text


def test_json_stays_valid_and_untouched_elsewhere():
    raw = '{"a": "E-mail: jane@example.edu\\nTel.: +1 801 555 0123", "b": [1, 2.50, "caf\\u00e9"], "c": "ok"}'
    new = redact_json_text(raw)
    assert json.loads(new) == {"a": f"E-mail: {E}\nTel.: {P}", "b": [1, 2.5, "café"], "c": "ok"}
    assert new.endswith('[1, 2.50, "caf\\u00e9"], "c": "ok"}')


def test_scrub_nested():
    counts = {}
    assert scrub({"k": ["a@example.org", 3, ("Tel: 801-555-0123",)]}, counts) == {"k": [E, 3, (f"Tel: {P}",)]}
    assert counts == {"email": 1, "phone": 1}


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok")
