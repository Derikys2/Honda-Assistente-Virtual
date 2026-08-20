"""Detecção tolerante da palavra de ativação no experimento Whisper."""


WAKE_WORD = "Honda"
WAKE_WORD_VARIATIONS = {"honda", "ronda", "onda"}


def detectar_wake_word(texto_normalizado: str) -> tuple[str | None, str | None]:
    """Detecta a wake word somente no início e separa o restante do comando."""
    palavras = texto_normalizado.split()
    if not palavras or palavras[0] not in WAKE_WORD_VARIATIONS:
        return None, None

    comando = " ".join(palavras[1:])
    return WAKE_WORD, comando
