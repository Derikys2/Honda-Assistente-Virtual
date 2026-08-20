"""Máquina de estados experimental para espera e ativação da Honda."""

from dataclasses import dataclass
from enum import Enum, auto

from .wake_word import detectar_wake_word


class EstadoWakeMode(Enum):
    ESPERA = auto()
    ATIVO = auto()


@dataclass(frozen=True)
class ResultadoWakeMode:
    """Resultado da análise de uma frase em determinado estado."""

    wake_word: str | None = None
    comando: str | None = None
    deve_responder: bool = False
    ignorado: bool = False


class WakeModeController:
    """Controla as transições sem acessar microfone, voz ou ações externas."""

    def __init__(self) -> None:
        self.estado = EstadoWakeMode.ESPERA

    def receber_texto(self, texto_normalizado: str) -> ResultadoWakeMode:
        """Analisa uma transcrição normalizada conforme o estado atual."""
        if self.estado is EstadoWakeMode.ESPERA:
            wake_word, comando = detectar_wake_word(texto_normalizado)
            if wake_word is None:
                return ResultadoWakeMode(ignorado=True)

            self.estado = EstadoWakeMode.ATIVO
            if comando:
                return ResultadoWakeMode(wake_word=wake_word, comando=comando)
            return ResultadoWakeMode(wake_word=wake_word, deve_responder=True)

        # No modo ativo, a próxima frase é o comando e não exige nova wake word.
        wake_word, comando_sem_wake = detectar_wake_word(texto_normalizado)
        comando = comando_sem_wake if wake_word else texto_normalizado.strip()
        if not comando:
            return ResultadoWakeMode(ignorado=True)
        return ResultadoWakeMode(wake_word=wake_word, comando=comando)

    def voltar_para_espera(self) -> None:
        """Finaliza processamento ou timeout e retorna ao estado inicial."""
        self.estado = EstadoWakeMode.ESPERA
