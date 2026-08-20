"""Testes da Honda que não acessam microfone, navegador ou programas reais."""

import unittest
from datetime import datetime
from unittest.mock import Mock, patch

import assistente


class TestAssistente(unittest.TestCase):
    def setUp(self) -> None:
        self.voz = Mock()

    def test_palavra_de_ativacao(self) -> None:
        self.assertEqual(
            assistente.extrair_comando_ativado("Honda, abrir YouTube"),
            "abrir youtube",
        )
        self.assertIsNone(assistente.extrair_comando_ativado("abrir YouTube"))

    def test_falar_processa_a_fila_de_voz(self) -> None:
        mecanismo = Mock()
        assistente.falar(mecanismo, "Teste de voz da Honda")
        mecanismo.proxy.setBusy.assert_called_once_with(True)
        mecanismo.say.assert_called_once_with("Teste de voz da Honda")
        mecanismo.runAndWait.assert_called_once_with()

    def test_duas_respostas_por_voz_consecutivas(self) -> None:
        mecanismo = Mock()
        assistente.falar(mecanismo, "Primeira resposta")
        assistente.falar(mecanismo, "Segunda resposta")
        self.assertEqual(mecanismo.proxy.setBusy.call_count, 2)
        self.assertEqual(mecanismo.say.call_count, 2)
        self.assertEqual(mecanismo.runAndWait.call_count, 2)

    def test_configuracao_estavel_do_reconhecedor(self) -> None:
        reconhecedor = assistente.configurar_reconhecedor()
        self.assertEqual(reconhecedor.pause_threshold, 0.8)
        self.assertEqual(reconhecedor.non_speaking_duration, 0.5)
        self.assertEqual(reconhecedor.phrase_threshold, 0.3)
        self.assertEqual(assistente.IDIOMA, "pt-BR")

    @patch("assistente.falar")
    @patch("assistente.webbrowser.open")
    def test_pesquisa_google(self, abrir: Mock, _falar: Mock) -> None:
        reconhecido = assistente.pesquisar_google("pesquise por python", self.voz)
        self.assertTrue(reconhecido)
        self.assertIn("google.com/search?q=python", abrir.call_args.args[0])

    @patch("assistente.falar")
    @patch("assistente.webbrowser.open")
    def test_pesquisa_youtube(self, abrir: Mock, _falar: Mock) -> None:
        reconhecido = assistente.pesquisar_youtube(
            "procure no youtube musicas para estudar", self.voz
        )
        self.assertTrue(reconhecido)
        self.assertIn("youtube.com/results?search_query=musicas+para+estudar", abrir.call_args.args[0])

    @patch("assistente.pesquisar_youtube", return_value=False)
    @patch("assistente.pesquisar_google", return_value=False)
    @patch("assistente.abrir_programa")
    def test_abertura_de_programa(self, abrir: Mock, *_pesquisas: Mock) -> None:
        assistente.executar_comando("abrir visual studio code", self.voz)
        abrir.assert_called_once_with("visual studio code", self.voz)

    @patch("assistente.pesquisar_youtube", return_value=False)
    @patch("assistente.pesquisar_google", return_value=False)
    @patch("assistente.controlar_volume")
    def test_controle_de_volume(self, controlar: Mock, *_pesquisas: Mock) -> None:
        assistente.executar_comando("tire do mudo", self.voz)
        controlar.assert_called_once_with("ativar", self.voz)

    @patch("assistente.pesquisar_youtube", return_value=False)
    @patch("assistente.pesquisar_google", return_value=False)
    @patch("assistente.abrir_pasta")
    def test_abertura_de_pasta(self, abrir: Mock, *_pesquisas: Mock) -> None:
        assistente.executar_comando("abrir area de trabalho", self.voz)
        abrir.assert_called_once_with("área de trabalho", self.voz)

    @patch("assistente.abrir_pasta")
    def test_variacoes_de_downloads(self, abrir: Mock) -> None:
        variacoes = (
            "abrir downloads",
            "abra downloads",
            "abrir a pasta downloads",
            "abra a pasta de downloads",
        )
        for comando in variacoes:
            with self.subTest(comando=comando):
                abrir.reset_mock()
                self.assertTrue(
                    assistente.executar_comando_mapeado(comando, self.voz)
                )
                abrir.assert_called_once_with("downloads", self.voz)

    @patch("assistente.falar")
    def test_variacoes_para_encerrar(self, falar: Mock) -> None:
        for comando in assistente.COMANDOS_ENCERRAR:
            with self.subTest(comando=comando):
                self.assertFalse(assistente.executar_comando(comando, self.voz))
        self.assertEqual(falar.call_count, len(assistente.COMANDOS_ENCERRAR))

    @patch("assistente.falar")
    def test_horario_natural_e_enviado_para_falar(self, falar: Mock) -> None:
        assistente.informar_horario(self.voz, datetime(2026, 8, 20, 17, 5))
        falar.assert_called_once_with(
            self.voz, "Agora são 17 horas e 5 minutos."
        )

    @patch("assistente.falar")
    def test_data_natural_e_enviada_para_falar(self, falar: Mock) -> None:
        assistente.informar_data(self.voz, datetime(2026, 8, 20, 17, 5))
        falar.assert_called_once_with(
            self.voz, "Hoje é quinta-feira, 20 de agosto de 2026."
        )

    def test_horario_seguido_de_data_na_mesma_voz(self) -> None:
        mecanismo = Mock()
        momento = datetime(2026, 8, 20, 17, 5)
        assistente.informar_horario(mecanismo, momento)
        assistente.informar_data(mecanismo, momento)
        self.assertEqual(mecanismo.say.call_count, 2)
        self.assertEqual(mecanismo.runAndWait.call_count, 2)

    def test_data_seguida_de_horario_na_mesma_voz(self) -> None:
        mecanismo = Mock()
        momento = datetime(2026, 8, 20, 17, 5)
        assistente.informar_data(mecanismo, momento)
        assistente.informar_horario(mecanismo, momento)
        self.assertEqual(mecanismo.say.call_count, 2)
        self.assertEqual(mecanismo.runAndWait.call_count, 2)

    @patch("assistente.falar")
    def test_funcao_de_teste_de_voz(self, falar: Mock) -> None:
        assistente.testar_voz(self.voz)
        falar.assert_called_once_with(self.voz, "Teste de voz da Honda")

    @patch("assistente.informar_horario")
    def test_variacao_qual_e_o_horario(self, informar: Mock) -> None:
        assistente.executar_comando("qual e o horario", self.voz)
        informar.assert_called_once_with(self.voz)

    @patch("assistente.falar")
    @patch("assistente.informar_data")
    @patch("assistente.informar_horario")
    @patch("assistente.abrir_pasta")
    @patch("assistente.abrir_programa")
    @patch("assistente.webbrowser.open")
    def test_comandos_principais_na_funcao_interprete(
        self,
        navegador: Mock,
        programa: Mock,
        pasta: Mock,
        horario: Mock,
        data: Mock,
        falar: Mock,
    ) -> None:
        casos = (
            "abrir google",
            "abrir youtube",
            "abrir calculadora",
            "abrir downloads",
            "que horas são",
            "qual a data de hoje",
        )
        for comando in casos:
            with self.subTest(comando=comando):
                self.assertTrue(assistente.executar_comando(comando, self.voz))

        self.assertEqual(navegador.call_count, 2)
        programa.assert_called_once_with("calculadora", self.voz)
        pasta.assert_called_once_with("downloads", self.voz)
        horario.assert_called_once_with(self.voz)
        data.assert_called_once_with(self.voz)

        self.assertFalse(assistente.executar_comando("encerrar", self.voz))
        falar.assert_any_call(self.voz, "Até logo!")


if __name__ == "__main__":
    unittest.main()
