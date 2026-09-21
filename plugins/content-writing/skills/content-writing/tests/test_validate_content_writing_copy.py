import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.validate_content_writing_copy import main, validate_document


class ValidateContentFlowCopyTests(unittest.TestCase):
    def write_doc(self, text: str) -> Path:
        self.tmp = TemporaryDirectory()
        path = Path(self.tmp.name) / "draft.md"
        path.write_text(text, encoding="utf-8")
        self.addCleanup(self.tmp.cleanup)
        return path

    def test_rejects_em_dash(self):
        findings = validate_document(self.write_doc("Pembuka — klaim."))
        self.assertTrue(
            any(f.rule_id == "no-em-dash" and f.severity == "error" for f in findings)
        )

    def test_rejects_multiple_h1_headings(self):
        findings = validate_document(self.write_doc("# Satu\n\n# Dua\n\nIsi."))
        self.assertTrue(any(f.rule_id == "single-h1" for f in findings))

    def test_rejects_substantive_heading_without_eighty_words(self):
        findings = validate_document(
            self.write_doc("## Format link\n\nTerlalu pendek.")
        )
        self.assertTrue(any(f.rule_id == "heading-prose-minimum" for f in findings))

    def test_accepts_heading_with_eighty_words_before_next_heading(self):
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(f"## Format link\n\n{prose}\n\n## FAQ\n\n{prose}")
        )
        self.assertFalse(any(f.rule_id == "heading-prose-minimum" for f in findings))

    def test_strict_mode_promotes_missing_message_plan_to_error(self):
        findings = validate_document(
            self.write_doc("# Judul\n\nIsi artikel."), strict=True
        )
        self.assertTrue(
            any(f.rule_id == "message-plan" and f.severity == "error" for f in findings)
        )

    def test_detects_unattributed_numeric_claim_as_advisory(self):
        findings = validate_document(
            self.write_doc("Sebanyak 73 persen bisnis berhasil.")
        )
        self.assertTrue(
            any(
                f.rule_id == "numeric-claim" and f.severity == "warning"
                for f in findings
            )
        )

    def test_embedded_message_brief_does_not_trip_heading_hierarchy(self):
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n"
                "### Message brief\n\n"
                "Reader: ...\n"
                "Desired result: ...\n"
                "Main obstacle: ...\n"
                "Available proof: ...\n"
                "Honest next action: ...\n\n"
                "## Section\n\n" + " ".join(["Kalimat berguna untuk pembaca."] * 80)
            ),
            strict=True,
        )
        self.assertFalse(any(f.rule_id == "heading-hierarchy" for f in findings))
        self.assertFalse(any(f.rule_id == "heading-prose-minimum" for f in findings))
        self.assertFalse(
            any(f.rule_id == "message-plan" and f.severity == "error" for f in findings)
        )

    def test_faq_container_with_short_intro_and_fat_children_passes(self):
        """The repository's recommended FAQ shape must not trip the floor.

        One H3 per question means the H2's own intro is legitimately short. The
        section is measured across its subtree, so the children's answers count.
        """
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n"
                "## Pertanyaan yang sering muncul\n\n"
                "Tiga pertanyaan ini muncul paling sering.\n\n"
                "### Apakah tautan bisa dipakai tanpa aplikasi bisnis?\n\n"
                f"{prose}\n\n"
                "### Apakah nomor harus nomor baru?\n\n"
                f"{prose}"
            )
        )
        self.assertFalse(any(f.rule_id == "heading-prose-minimum" for f in findings))

    def test_thin_h3_inside_a_fat_faq_container_still_fails(self):
        """Widening the measurement must not disable the floor on real leaves."""
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n"
                "## Pertanyaan yang sering muncul\n\n"
                "Tiga pertanyaan ini muncul paling sering.\n\n"
                "### Apakah tautan bisa dipakai tanpa aplikasi bisnis?\n\n"
                f"{prose}\n\n"
                "### Apakah nomor harus nomor baru?\n\n"
                "Terlalu pendek."
            )
        )
        self.assertTrue(any(f.rule_id == "heading-prose-minimum" for f in findings))

    def test_child_heading_text_does_not_count_as_parent_prose(self):
        """Headings are structure; only prose counts toward the floor.

        The child heading below is long enough that counting its own words would
        push the parent past the floor. Only the parent's one word of prose should
        count, so the parent must still fail.
        """
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n" "## Section\n\n" "Pendek.\n\n" f"### {'Kata ' * 90}\n"
            )
        )
        self.assertTrue(
            any(
                f.rule_id == "heading-prose-minimum" and "Section" in f.message
                for f in findings
            )
        )

    # --- Regressions found in whole-branch review ---------------------------

    def test_reference_message_brief_template_passes_strict(self):
        """The template the reference prescribes must not fail --strict."""
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n"
                "### Message brief\n"
                "- Reader: pemilik toko kecil\n"
                "- Immediate problem: belum punya tautan chat\n"
                "- Desired result: satu tautan yang bisa diklik\n"
                "- Main obstacle or objection: terasa teknis\n"
                "- Available proof: dokumentasi resmi, bisa diuji sendiri\n"
                "- Honest next action: buat satu tautan lalu uji\n\n"
                "## Section\n\n" + prose
            ),
            strict=True,
        )
        self.assertFalse(any(f.rule_id == "message-plan" for f in findings))

    def test_alternative_obstacle_label_is_accepted(self):
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n### Message brief\n"
                "- Reader: a\n- Desired result: b\n- Objection: c\n"
                "- Available proof: d\n- Honest next action: e\n\n"
                "## Section\n\n" + prose
            ),
            strict=True,
        )
        self.assertFalse(any(f.rule_id == "message-plan" for f in findings))

    def test_unclosed_fence_is_blocking_not_silent(self):
        """An open fence truncates the document; that must be an error."""
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n## A\n\n" + prose + "\n\n```\ncode\n\n## B\n\nDua kata.\n"
            )
        )
        self.assertTrue(
            any(
                f.rule_id == "fence-unclosed" and f.severity == "error"
                for f in findings
            )
        )

    def test_closed_fence_still_hides_heading_like_content(self):
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n```\n# Bukan judul\n```\n\n## Section\n\n" + prose
            )
        )
        self.assertFalse(any(f.rule_id == "single-h1" for f in findings))

    def test_shorter_closing_fence_does_not_close_a_longer_one(self):
        """A fence inside a snippet must not terminate its container."""
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n````\n```\n# Bukan judul\n````\n\n## Section\n\n" + prose
            )
        )
        self.assertFalse(any(f.rule_id == "single-h1" for f in findings))
        self.assertFalse(any(f.rule_id == "fence-unclosed" for f in findings))

    def test_daftar_isi_heading_is_not_prose(self):
        """An H2 table of contents must be exempt, not counted and flagged."""
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        toc = "\n".join(f"- [Bagian {i}](#b{i})" for i in range(1, 9))
        findings = validate_document(
            self.write_doc(
                f"# Judul\n\n## Daftar Isi\n\n{toc}\n\n## Section\n\n{prose}"
            )
        )
        self.assertFalse(
            any(
                f.rule_id == "heading-prose-minimum" and "Daftar Isi" in f.message
                for f in findings
            )
        )

    def test_table_rows_do_not_satisfy_the_prose_floor(self):
        """A section made only of a table is not a prose section."""
        rows = "\n".join(
            "| " + " | ".join([f"nilai{j}{k}" for k in range(6)]) + " |"
            for j in range(20)
        )
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n## Section\n\n"
                "| A | B | C | D | E | F |\n|---|---|---|---|---|---|\n" + rows + "\n"
            )
        )
        self.assertTrue(any(f.rule_id == "heading-prose-minimum" for f in findings))

    def test_em_dash_inside_fence_is_not_flagged(self):
        """strip_em_dash.py leaves fenced content alone, so this must not block."""
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc("# Judul\n\n## Section\n\n```\na — b\n```\n\n" + prose)
        )
        self.assertFalse(any(f.rule_id == "no-em-dash" for f in findings))

    def test_vague_source_words_do_not_suppress_numeric_claim(self):
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n## Section\n\nVolume 6.600 per bulan menurut data terbaru.\n"
            )
        )
        self.assertTrue(any(f.rule_id == "numeric-claim" for f in findings))

    def test_citation_marker_still_suppresses_numeric_claim(self):
        findings = validate_document(
            self.write_doc("# Judul\n\n## Section\n\nVolume 6.600 per bulan [1].\n")
        )
        self.assertFalse(any(f.rule_id == "numeric-claim" for f in findings))

    def test_bare_year_does_not_satisfy_cta_specificity(self):
        prose = " ".join(["Kalimat berguna untuk pembaca."] * 80)
        findings = validate_document(
            self.write_doc(
                "# Judul\n\n## Kesimpulan\n\nKlik di sini pada 2026.\n\n" + prose
            )
        )
        self.assertTrue(any(f.rule_id == "cta-specificity" for f in findings))

    def test_stale_monthly_series_is_flagged(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n"
                "Volume: 6600 (202508), 5400 (202507).\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_current_monthly_series_is_not_flagged(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n"
                "Volume: 3600 (202608), 2900 (202607).\n"
            )
        )
        self.assertFalse(any(f.rule_id == "stale-series" for f in findings))

    def test_stale_series_needs_a_declared_date(self):
        findings = validate_document(
            self.write_doc("# Audit\n\nVolume: 6600 (202508).\n")
        )
        self.assertFalse(any(f.rule_id == "stale-series" for f in findings))

    def test_brief_mode_skips_prose_floor_but_keeps_structure(self):
        """A planning doc has headings over tables, not prose sections."""
        findings = validate_document(
            self.write_doc(
                "# Mini-brief\n\n## Framework\n\n| A | B |\n|---|---|\n| x | y |\n"
            ),
            brief=True,
        )
        self.assertFalse(any(f.rule_id == "heading-prose-minimum" for f in findings))

    def test_brief_mode_still_blocks_em_dash_and_hierarchy(self):
        findings = validate_document(
            self.write_doc("# Mini-brief — coret\n\n#### Lompat dari H1\n"),
            brief=True,
        )
        self.assertTrue(any(f.rule_id == "no-em-dash" for f in findings))
        self.assertTrue(any(f.rule_id == "heading-hierarchy" for f in findings))

    def test_brief_mode_still_flags_stale_series(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\nVolume 6600 (202508).\n"
            ),
            brief=True,
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_article_mode_still_applies_the_prose_floor(self):
        findings = validate_document(
            self.write_doc("# Artikel\n\n## Bagian\n\nTerlalu pendek.\n")
        )
        self.assertTrue(any(f.rule_id == "heading-prose-minimum" for f in findings))

    # --- Residuals from the round-2 re-review -------------------------------

    def test_unclosed_fence_reports_a_line_number(self):
        """A blocking error must say where it is, even with fences in a snippet."""
        findings = validate_document(
            self.write_doc("# J\n\n## A\n\n```\n```python\n\n## B\n\nPendek.\n")
        )
        fence = [f for f in findings if f.rule_id == "fence-unclosed"]
        self.assertEqual(len(fence), 1)
        self.assertIsNotNone(fence[0].line)
        self.assertEqual(fence[0].line, 5)

    def test_page_range_is_not_series_evidence(self):
        """A date range carries no measured value, so it is not a series."""
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\nHalaman 202501-202503 dibahas.\n"
            )
        )
        self.assertFalse(any(f.rule_id == "stale-series" for f in findings))

    def test_bare_periods_without_values_are_not_series_evidence(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\nLihat 202501 dan 202503.\n"
            )
        )
        self.assertFalse(any(f.rule_id == "stale-series" for f in findings))

    def test_series_value_before_period_is_detected(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n6600 (202408), 6600 (202409).\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_series_value_after_period_is_detected(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n202408: 6600, 202409: 6600.\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_brief_and_strict_together_is_rejected(self):
        """The two flags contradict; combining them must not silently pass."""
        path = self.write_doc("# B\n\n### Message brief\n\n## S\n")
        with contextlib.redirect_stderr(io.StringIO()):
            code = main([str(path), "--brief", "--strict"])
        self.assertEqual(code, 2)

    def test_bold_labelled_period_counts_as_series_evidence(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n**202408**: 6600\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_unicode_dash_range_is_not_series_evidence(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\nRentang 202501–202503, 1200 halaman.\n"
            )
        )
        self.assertFalse(any(f.rule_id == "stale-series" for f in findings))

    # --- Series spellings a real audit actually uses -------------------------

    def test_hyphenated_month_is_series_evidence(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n2025-09: 2900\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_hyphenated_month_in_parentheses_is_series_evidence(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\nVolume 2900 (2025-09)\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_bold_table_cells_are_series_evidence(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n| **202509** | **2900** |\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_reversed_parentheses_are_series_evidence(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n(202509) 2900\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_en_dash_separator_is_series_evidence(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n202509 – 2900\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_indonesian_long_date_form_anchors_the_check(self):
        """The repository's own briefs write the date in this form."""
        findings = validate_document(
            self.write_doc(
                "# Audit\n\n**Tanggal pengambilan data:** 13 September 2026\n\n"
                "Volume 6600 (202508)\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_recent_iso_date_does_not_mask_a_stale_series(self):
        """A full ISO date is a date, not "period 2026-08 with value 01"."""
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n"
                "Volume 2900 (202501).\n\nDiperbarui 2026-08-01.\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_bare_iso_date_line_does_not_mask_a_stale_series(self):
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\n"
                "Volume 2900 (202501).\n\n2026-08-01\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_hyphen_month_without_day_still_counts(self):
        """The guard targets `YYYY-MM-DD`, not the legitimate `YYYY-MM` period."""
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nTanggal pengambilan data: 2026-09-13\n\nVolume 2900 (2025-09)\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_english_collected_label_anchors_the_check(self):
        findings = validate_document(
            self.write_doc(
                "# Brief\n\nData collected: 2026-08-24 (Ubersuggest, locId 2360)\n\n"
                "Volume 6600 (202508)\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))

    def test_bare_tanggal_label_does_not_anchor(self):
        """A bare `Tanggal:` is ambiguous (release date, review date), so it must not."""
        findings = validate_document(
            self.write_doc(
                "# Audit\n\n**Tanggal:** 3 September 2026\n\nVolume 6600 (202508)\n"
            )
        )
        self.assertFalse(any(f.rule_id == "stale-series" for f in findings))

    def test_future_roadmap_date_does_not_become_the_anchor(self):
        """An unlabelled forward date must not make a current series look stale."""
        findings = validate_document(
            self.write_doc("# Audit\n\nRilis 2027-01-15. Volume 2900 (202601)\n")
        )
        self.assertFalse(any(f.rule_id == "stale-series" for f in findings))

    def test_labelled_date_beside_a_roadmap_date_still_anchors(self):
        """The declared date is the yardstick even when another date follows it."""
        findings = validate_document(
            self.write_doc(
                "# Audit\n\nRilis 2027-01-15. Tanggal pengambilan data: 2026-09-13\n\n"
                "Volume 2900 (202601)\n"
            )
        )
        self.assertTrue(any(f.rule_id == "stale-series" for f in findings))


if __name__ == "__main__":
    unittest.main()
