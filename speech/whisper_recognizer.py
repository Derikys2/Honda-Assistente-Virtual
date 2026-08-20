"""Reconhecimento experimental de português usando faster-whisper."""

from time import perf_counter

import numpy as np
import speech_recognition as sr
from faster_whisper import WhisperModel


# Altere estas constantes para comparar outros modelos ou dispositivos.
DEFAULT_MODEL_SIZE = "small"
DEFAULT_DEVICE = "cpu"
DEFAULT_COMPUTE_TYPE = "int8"
SAMPLE_RATE = 16_000


class WhisperRecognizer:
    """Mantém um único modelo carregado e transcreve frases independentes."""

    def __init__(
        self,
        model_size: str = DEFAULT_MODEL_SIZE,
        device: str = DEFAULT_DEVICE,
        compute_type: str = DEFAULT_COMPUTE_TYPE,
    ) -> None:
        self.model_size = model_size
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
        )

    @staticmethod
    def preparar_audio(audio: sr.AudioData) -> np.ndarray:
        """Converte o áudio do microfone para PCM mono de 16 kHz."""
        dados = audio.get_raw_data(convert_rate=SAMPLE_RATE, convert_width=2)
        amostras = np.frombuffer(dados, dtype=np.int16)
        return amostras.astype(np.float32) / 32768.0

    def transcrever(self, audio: sr.AudioData) -> tuple[str, float]:
        """Retorna o texto integral e somente o tempo gasto na transcrição."""
        amostras = self.preparar_audio(audio)

        inicio = perf_counter()
        segmentos, _informacoes = self.model.transcribe(
            amostras,
            language="pt",
            beam_size=5,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500},
            condition_on_previous_text=False,
        )
        # A transcrição é lazy; consumir os segmentos faz parte da inferência.
        texto = " ".join(segmento.text.strip() for segmento in segmentos).strip()
        tempo = perf_counter() - inicio
        return texto, tempo
