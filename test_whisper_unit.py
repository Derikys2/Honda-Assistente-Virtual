"""Testes do reconhecimento experimental que não usam modelo ou microfone reais."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
import speech_recognition as sr

import test_whisper
from speech.text_normalizer import normalizar_texto
from speech.wake_mode import EstadoWakeMode, WakeModeController
from speech.wake_word import detectar_wake_word
from speech.whisper_recognizer import SAMPLE_RATE, WhisperRecognizer


class TestWhisperRecognizer(unittest.TestCase):
    def setUp(self) -> None:
        self.audio = sr.AudioData(b"\x00\x00" * 320, SAMPLE_RATE, 2)

    def test_preparar_audio(self) -> None:
        amostras = WhisperRecognizer.preparar_audio(self.audio)
        self.assertEqual(amostras.dtype, np.float32)
        self.assertEqual(len(amostras), 320)

    @patch("speech.whisper_recognizer.WhisperModel")
    def test_modelo_e_carregado_uma_vez(self, modelo: Mock) -> None:
        modelo.return_value.transcribe.side_effect = lambda *_args, **_kwargs: (
            iter([SimpleNamespace(text=" Honda, abrir downloads ")]),
            Mock(),
        )
        reconhecedor = WhisperRecognizer()

        texto1, _ = reconhecedor.transcrever(self.audio)
        texto2, _ = reconhecedor.transcrever(self.audio)

        modelo.assert_called_once_with("small", device="cpu", compute_type="int8")
        self.assertEqual(texto1, "Honda, abrir downloads")
        self.assertEqual(texto2, "Honda, abrir downloads")

        argumentos = modelo.return_value.transcribe.call_args.kwargs
        self.assertEqual(argumentos["language"], "pt")
        self.assertTrue(argumentos["vad_filter"])

    def test_erro_de_transcricao_e_propagado_para_o_script_tratar(self) -> None:
        reconhecedor = WhisperRecognizer.__new__(WhisperRecognizer)
        reconhecedor.model = Mock()
        reconhecedor.model.transcribe.side_effect = RuntimeError("falha simulada")

        with self.assertRaisesRegex(RuntimeError, "falha simulada"):
            reconhecedor.transcrever(self.audio)

    @patch("test_whisper.sr.Microphone", side_effect=OSError("sem microfone"))
    def test_ausencia_de_microfone(self, _microfone: Mock) -> None:
        with self.assertRaisesRegex(OSError, "sem microfone"):
            test_whisper.gravar_frase(sr.Recognizer())


class TestNormalizacaoDeTexto(unittest.TestCase):
    def test_equivalencias_solicitadas(self) -> None:
        casos = {
            "Honda abra download": "honda abrir downloads",
            "Honda abre downloads": "honda abrir downloads",
            "Honda desligue": "honda desligar",
            "Honda procure Python": "honda pesquisar python",
            "Honda busque curso de Python": "honda pesquisar curso de python",
            "Honda aumente o volume": "honda aumentar o volume",
            "Honda diminua o volume": "honda diminuir o volume",
        }

        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                self.assertEqual(normalizar_texto(texto), esperado)

    def test_remove_pontuacao_e_espacos_duplicados(self) -> None:
        self.assertEqual(
            normalizar_texto("  Honda,   abra Download.  "),
            "honda abrir downloads",
        )

    def test_variacoes_de_abrir_reconhecidas_pelo_whisper(self) -> None:
        casos = {
            "Honda abri downloads": "honda abrir downloads",
            "Honda abre download": "honda abrir downloads",
            "Honda abra downloads": "honda abrir downloads",
        }

        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                self.assertEqual(normalizar_texto(texto), esperado)


class TestDeteccaoDaWakeWord(unittest.TestCase):
    def test_variacoes_validas_no_inicio(self) -> None:
        casos = (
            "honda abrir downloads",
            "ronda abrir downloads",
            "onda abrir downloads",
        )

        for texto in casos:
            with self.subTest(texto=texto):
                wake_word, comando = detectar_wake_word(texto)
                self.assertEqual(wake_word, "Honda")
                self.assertEqual(comando, "abrir downloads")

    def test_frase_sem_wake_word(self) -> None:
        self.assertEqual(detectar_wake_word("abrir downloads"), (None, None))

    def test_ronda_no_meio_nao_e_wake_word(self) -> None:
        self.assertEqual(
            detectar_wake_word("fazer uma ronda hoje"),
            (None, None),
        )


class TestWakeModeController(unittest.TestCase):
    def setUp(self) -> None:
        self.controlador = WakeModeController()

    def test_a_wake_isolada_ativa_e_proximo_texto_vira_comando(self) -> None:
        ativacao = self.controlador.receber_texto("honda")
        self.assertTrue(ativacao.deve_responder)
        self.assertEqual(self.controlador.estado, EstadoWakeMode.ATIVO)

        comando = self.controlador.receber_texto("abrir downloads")
        self.assertEqual(comando.comando, "abrir downloads")

    def test_b_wake_com_comando_nao_pede_resposta(self) -> None:
        resultado = self.controlador.receber_texto("honda que horas sao")
        self.assertEqual(resultado.wake_word, "Honda")
        self.assertEqual(resultado.comando, "que horas sao")
        self.assertFalse(resultado.deve_responder)

    def test_c_frase_comum_em_espera_e_ignorada(self) -> None:
        resultado = self.controlador.receber_texto("abrir downloads")
        self.assertTrue(resultado.ignorado)
        self.assertEqual(self.controlador.estado, EstadoWakeMode.ESPERA)

    def test_d_ronda_isolada_ativa_como_honda(self) -> None:
        resultado = self.controlador.receber_texto("ronda")
        self.assertEqual(resultado.wake_word, "Honda")
        self.assertTrue(resultado.deve_responder)
        self.assertEqual(self.controlador.estado, EstadoWakeMode.ATIVO)

    def test_e_onda_com_comando_imediato(self) -> None:
        resultado = self.controlador.receber_texto("onda que horas sao")
        self.assertEqual(resultado.wake_word, "Honda")
        self.assertEqual(resultado.comando, "que horas sao")

    def test_f_timeout_volta_para_espera(self) -> None:
        self.controlador.receber_texto("honda")
        self.controlador.voltar_para_espera()
        self.assertEqual(self.controlador.estado, EstadoWakeMode.ESPERA)

    def test_g_processamento_volta_para_espera(self) -> None:
        resultado = self.controlador.receber_texto("honda que horas sao")
        self.assertEqual(resultado.comando, "que horas sao")
        self.controlador.voltar_para_espera()
        self.assertEqual(self.controlador.estado, EstadoWakeMode.ESPERA)


if __name__ == "__main__":
    unittest.main()
