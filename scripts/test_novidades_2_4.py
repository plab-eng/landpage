"""Novidades do add-in 2.4.0/2.4.1 em solucoes.html (14/11/2026).
Decisões do José: MCP grátis em qualquer plataforma; chat só no Júnior e no Pleno;
Fábrica de plugins a partir do Júnior; as 4 ferramentas de Navisworks/Civil 3D
seguem em desenvolvimento; "AutoCAD" sai do "Em breve" do Sênior.
Precisa do beautifulsoup4: python -m unittest scripts/test_novidades_2_4.py"""
import os
import unittest

from bs4 import BeautifulSoup

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pagina():
    with open(os.path.join(RAIZ, "solucoes.html"), encoding="utf-8") as f:
        return BeautifulSoup(f.read(), "html.parser")


def texto(no):
    return " ".join(no.get_text(" ").split())


class AlemDoRevit(unittest.TestCase):
    def setUp(self):
        self.secao = pagina().find(id="outras-plataformas")
        self.cad = self.secao.find(id="plab-cad")

    def test_cad_disponivel_nas_quatro_plataformas(self):
        # 2.5.0 (27/11/2026): entrou o ZWCAD.
        cartoes = {texto(c.h3): c for c in self.cad.select(".botao-card")}
        self.assertEqual(sorted(cartoes), ["AutoCAD", "Civil 3D", "Navisworks", "ZWCAD"])

    def test_mcp_gratis_e_chat_so_no_pago(self):
        for c in self.cad.select(".botao-card"):
            self.assertIn("MCP grátis", texto(c), texto(c.h3))
        # 2.4.2: o chat do Júnior/Pleno vale em todos os programas.
        for c in self.cad.select(".botao-card"):
            self.assertIn("Chat: Júnior e Pleno", texto(c), texto(c.h3))

    def test_zwcad_sem_fabrica(self):
        # 2.5.0: a Fábrica de plugins não vem para o ZWCAD.
        c = next(x for x in self.cad.select(".botao-card") if texto(x.h3) == "ZWCAD")
        self.assertIn("2022 a 2026", texto(c))
        self.assertNotIn("Fábrica", texto(c))

    def test_ferramentas_de_coordenacao_e_infra(self):
        # 2.4.6/2.4.7: Clash Works (Revit grátis, Navisworks a partir do Júnior), Verificador
        # de traçado e Distribuição no Civil 3D (Júnior e Pleno). Só a Quantificação falta.
        dev = self.secao.find(id="em-desenvolvimento-cad")
        cartoes = {texto(c.h3): texto(c) for c in dev.select(".botao-card")}
        self.assertEqual(sorted(cartoes), ["Clash Works", "Distribuição de terraplenagem",
                                           "Quantificação para o P-LAB OS", "Verificador de traçado"])
        self.assertIn("Em desenvolvimento", cartoes["Quantificação para o P-LAB OS"])
        for nome in ("Clash Works", "Verificador de traçado", "Distribuição de terraplenagem"):
            self.assertIn("Disponível", cartoes[nome], nome)
            self.assertNotIn("Em desenvolvimento", cartoes[nome], nome)
        self.assertIn("Revit grátis", cartoes["Clash Works"])

    def test_botoes_do_civil_e_navis_vem_com_a_assinatura(self):
        # 03/12/2026, José: os botões do Civil 3D e do Navisworks vêm com o Júnior em diante;
        # nada de preço sob consulta.
        sec = texto(self.secao)
        self.assertNotIn("sob consulta", sec.lower())
        self.assertNotIn("proposta", sec.lower())
        for nome in ("Civil 3D", "Navisworks"):
            c = next(x for x in self.cad.select(".botao-card") if texto(x.h3) == nome)
            self.assertIn("Botões: a partir do Júnior", texto(c), nome)
        self.assertIsNotNone(self.secao.select_one('a[href="#assistant"]'))


class Assistant(unittest.TestCase):
    def setUp(self):
        self.sopa = pagina()

    def test_fabrica_de_plugins_a_partir_do_junior(self):
        c = self.sopa.find(id="fabrica-plugins")
        self.assertIn("Júnior e Pleno", texto(c))

    def test_modelos_de_pedido(self):
        self.assertIn("Júnior e Pleno", texto(self.sopa.find(id="modelos-pedido")))

    def test_agente_externo_lista_os_programas_novos(self):
        c = texto(self.sopa.find(id="agente-externo"))
        for prog in ("Claude Code", "Claude Desktop", "Codex", "Cursor", "VS Code", "Antigravity", "Gemini CLI"):
            self.assertIn(prog, c)
        self.assertIn("AutoCAD", c)
        self.assertIn("ZWCAD", c)

    def test_senior_nao_promete_mais_autocad(self):
        senior = self.sopa.select_one("#assistant .plano-card--em-breve")
        self.assertNotIn("AutoCAD", texto(senior))
        for nome in ("Rhino", "Blender", "Archicad", "GstarCAD"):
            self.assertIn(nome, texto(senior))
        self.assertNotIn("ZWCAD", texto(senior))  # saiu na 2.5.0


class NomesDosPlanosNaoSeTraduzem(unittest.TestCase):
    def test_pleno_nas_etiquetas_fica_fora_do_deepl(self):
        # 15/11/2026: o DeepL fazia "Júnior e Pleno" virar "Junior and Full Member".
        for tag in pagina().select(".plano-tag"):
            if "Pleno" not in tag.get_text():
                continue
            protegidos = [n for n in tag.select("[data-no-translate]") if "Pleno" in n.get_text()]
            self.assertTrue(protegidos or tag.has_attr("data-no-translate"), str(tag))


if __name__ == "__main__":
    unittest.main()
