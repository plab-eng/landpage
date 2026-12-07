"""Novidades do add-in 2.5.2 em solucoes.html e no catálogo do site (06/12/2026).
Decisões do José: no site o botão sai "Eletrodutos" (na ribbon é "eletrodutos");
Quadros Monitorados já saiu (no botão Elétrica), então o Em breve vira só
"Quadros: redimensionar". O agente externo ganhou o "Sempre permitir" no Revit.
Precisa do beautifulsoup4: python -m unittest scripts/test_novidades_2_5_2.py"""
import json
import os
import sys
import unittest

from bs4 import BeautifulSoup

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
import montar_catalogo  # noqa: E402


def pagina():
    with open(os.path.join(RAIZ, "solucoes.html"), encoding="utf-8") as f:
        return BeautifulSoup(f.read(), "html.parser")


def config():
    with open(os.path.join(RAIZ, "scripts", "catalogo_site.json"), encoding="utf-8") as f:
        return json.load(f)


def texto(no):
    return " ".join(no.get_text(" ").split())


def cartao_mep(sopa):
    for c in sopa.select(".modulo-card"):
        if c.h3 and texto(c.h3) == "MEP":
            return c
    raise AssertionError("cartão MEP não encontrado")


class AgenteExterno(unittest.TestCase):
    def test_sempre_permitir_no_revit(self):
        c = texto(pagina().find(id="agente-externo"))
        self.assertIn("Sempre permitir", c)
        self.assertNotIn("sempre perguntam", c)


class CartaoMep(unittest.TestCase):
    def test_fiacao_com_tag_e_quadros_monitorados(self):
        c = texto(cartao_mep(pagina()))
        self.assertIn("Quadros Monitorados", c)
        self.assertIn("tag", c)
        self.assertIn("bitola", c)


class MepPago(unittest.TestCase):
    def test_topo_dos_planos_nao_diz_tudo_gratis(self):
        # MEP pago desde 06/12/2026 (add-in 2.5.2, landpage #28).
        c = texto(pagina().find(attrs={"data-i18n": "pl-lead"}))
        self.assertNotIn("gratuito para todos", c)
        self.assertIn("MEP", c)


class CatalogoMep(unittest.TestCase):
    def setUp(self):
        self.config = config()
        # Painel MEP como saiu no catalogo.json da 2.5.2.
        rotulos = [("PLAB_Mep_Eletrica", "Elétrica"), ("PLAB_Mep_Fiacao", "Fiação"),
                   ("PLAB_Mep_Circuitos", "Circuitos"), ("PLAB_Mep_Eletrodutos", "eletrodutos"),
                   ("PLAB_Mep_ConectarTubos", "Conectar Tubos"), ("PLAB_Mep_TaxaOcupacao", "Taxa de Ocupação")]
        self.catalogo = {"versao": "2.5.2", "botoes": [
            {"id": i, "rotulo": r, "painel": "MEP", "flag": "mep", "flag_painel": "mep"} for i, r in rotulos]}

    def test_eletrodutos_com_maiuscula_no_site(self):
        itens = [t for t, em_breve in montar_catalogo.itens_do_cartao(self.catalogo, self.config, "mep") if not em_breve]
        self.assertIn("Eletrodutos", itens)
        self.assertNotIn("eletrodutos", itens)

    def test_quadros_em_breve_so_redimensionar(self):
        em_breve = self.config["em_breve"]["mep"]
        self.assertIn("Quadros: redimensionar", em_breve)
        self.assertFalse([t for t in em_breve if "monitorar" in t])


if __name__ == "__main__":
    unittest.main()
