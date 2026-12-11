import unittest

from simular import Evento, avaliar


class ControlesDeAutenticacaoTest(unittest.TestCase):
    def test_limite_por_conta_conta_falhas_de_origens_distintas(self):
        eventos = [Evento(t, "FTP", "conta-a", origem, "falha")
                   for t, origem in enumerate(("origem-a", "origem-b", "origem-c"))]
        eventos.append(Evento(3, "FTP", "conta-a", "origem-d", "sucesso"))
        self.assertEqual(list(avaliar(eventos))[-1], "restrição temporária por conta")

    def test_falhas_expiram_no_limite_da_janela(self):
        eventos = [Evento(0, "Web", "conta-a", "origem-a", "falha")] * 3
        eventos.extend(Evento(t, "Web", "conta-a", "origem-a", "sucesso") for t in (59, 60))
        self.assertEqual(list(avaliar(eventos))[-2:], ["restrição temporária por conta", "sucesso"])

    def test_alerta_exige_contas_distintas_da_mesma_origem_no_mesmo_servico(self):
        eventos = [
            Evento(0, "SMB", "conta-a", "origem-a", "falha"),
            Evento(1, "SMB", "conta-a", "origem-a", "falha"),
            Evento(2, "SMB", "conta-b", "origem-b", "falha"),
            Evento(3, "Web", "conta-b", "origem-a", "falha"),
            Evento(4, "SMB", "conta-c", "origem-a", "falha"),
            Evento(5, "SMB", "conta-d", "origem-a", "falha"),
        ]
        self.assertEqual(list(avaliar(eventos)), ["falha"] * 5 + ["falha com alerta de múltiplas contas"])
