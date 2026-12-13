#!/usr/bin/env python3
"""Testes de regressão do validador do site agrippa.tec.br."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_site import EXPECTED_IOS_URL, EXPECTED_PLAY_URL, validate_site


class CheckSiteRegressionTests(unittest.TestCase):
    def test_site_real_passa(self) -> None:
        errors, html_count = validate_site(ROOT)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(html_count, 10)

    def test_rejeita_troca_de_id_app_store_apenas_em_espanhol(self) -> None:
        es_path = "es/strabo/index.html"
        original = (ROOT / es_path).read_text(encoding="utf-8")
        tampered = original.replace(EXPECTED_IOS_URL, "https://apps.apple.com/app/id9999999999")
        errors, _ = validate_site(ROOT, html_overrides={es_path: tampered})
        self.assertTrue(
            any(es_path in e and "App Store" in e for e in errors),
            f"Esperado erro para App Store trocado em ES; obtido: {errors}",
        )

    def test_rejeita_troca_de_id_app_store_nos_tres_idiomas(self) -> None:
        fake = "https://apps.apple.com/app/id9999999999"
        overrides = {}
        for rel in ("strabo/index.html", "en/strabo/index.html", "es/strabo/index.html"):
            overrides[rel] = (ROOT / rel).read_text(encoding="utf-8").replace(EXPECTED_IOS_URL, fake)
        errors, _ = validate_site(ROOT, html_overrides=overrides)
        for rel in overrides:
            self.assertTrue(
                any(rel in e and "App Store" in e for e in errors),
                f"Esperado erro em {rel}; obtido: {errors}",
            )

    def test_rejeita_troca_de_id_google_play(self) -> None:
        pt_path = "strabo/index.html"
        tampered = (ROOT / pt_path).read_text(encoding="utf-8").replace(
            EXPECTED_PLAY_URL,
            "https://play.google.com/store/apps/details?id=com.outro.app",
        )
        errors, _ = validate_site(ROOT, html_overrides={pt_path: tampered})
        self.assertTrue(
            any(pt_path in e and "Google Play" in e for e in errors),
            f"Esperado erro para Google Play trocado; obtido: {errors}",
        )

    def test_rejeita_jornada_quebrada_home_para_strabo(self) -> None:
        en_home = "en/index.html"
        tampered = (ROOT / en_home).read_text(encoding="utf-8").replace('href="/en/strabo/"', 'href="#broken"')
        errors, _ = validate_site(ROOT, html_overrides={en_home: tampered})
        self.assertTrue(
            any("jornada EN" in e and "/en/strabo/" in e for e in errors),
            f"Esperado erro na jornada EN; obtido: {errors}",
        )


if __name__ == "__main__":
    unittest.main()
