import re

import pytest

from laut import naskah
from laut.svar import ROOT

PAPER = ROOT / "paper"
TEX = [PAPER / "main.tex", *sorted((PAPER / "sections").glob("*.tex"))]


@pytest.mark.parametrize("nama", naskah.TABEL)
def test_committed_tables_equal_the_estimation_output(nama):
    assert (naskah.TUJUAN / f"{nama}.tex").read_text(encoding="utf-8") == naskah.TABEL[nama]()


def test_every_ledger_id_in_the_paper_exists():
    ada = set(re.findall(r"^\| (F\d{3}) \|", (ROOT / "research" / "fakta-ledger.md").read_text(encoding="utf-8"), re.M))
    dipakai = {i for f in TEX + list(naskah.TUJUAN.glob("*.tex")) for i in re.findall(r"\bF\d{3}\b", f.read_text(encoding="utf-8"))}
    assert dipakai and dipakai <= ada


def test_citations_and_references_resolve():
    teks = "\n".join(re.sub(r"(?<!\\)%.*", "", f.read_text(encoding="utf-8")) for f in TEX)
    kunci = set(re.findall(r"@\w+\{(\w+),", (PAPER / "refs.bib").read_text(encoding="utf-8")))
    assert {k.strip() for g in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]*)\}", teks) for k in g.split(",")} == kunci
    label = re.findall(r"\\label\{([^}]*)\}", teks)
    assert len(label) == len(set(label))
    assert {k.strip() for g in re.findall(r"\\(?:eq)?[Cc]?ref\{([^}]*)\}", teks) for k in g.split(",")} <= set(label)


def test_every_table_file_names_its_source_on_the_first_line():
    for f in naskah.TUJUAN.glob("*.tex"):
        assert re.match(r"% (F\d{3}|Lampiran).*(output/|laut\.svar)", f.read_text(encoding="utf-8")), f.name


def test_numbers_in_prose_carry_a_source_comment():
    """Tiap paragraf yang memuat angka desimal atau persen didahului komentar sumber (ID ledger, disertasi, atau berkas).
    Lingkungan tabel yang memuat \\input{tables/...} dilewati: sumbernya ada di berkas tabel itu (test di atas)."""
    for f in (PAPER / "sections" / f"{n}.tex" for n in ("data", "methodology", "results", "robustness")):
        for par in re.split(r"\n\s*\n", f.read_text(encoding="utf-8")):
            isi = re.sub(r"(?<!\\)%.*", "", par)
            if re.search(r"\d\.\d|\d+ per cent", isi) and r"\input{tables/" not in isi:
                assert re.search(r"^\s*% .*(F\d{3}|thesis|docs/|src/|BIS|laut)", par, re.M), (f.name, isi.strip()[:120])
