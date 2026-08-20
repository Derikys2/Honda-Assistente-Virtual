"""Teste interativo do faster-whisper, independente da Honda principal."""

import speech_recognition as sr

from speech.text_normalizer import normalizar_texto
from speech.wake_word import detectar_wake_word
from speech.whisper_recognizer import DEFAULT_MODEL_SIZE, WhisperRecognizer


TIMEOUT_INICIO_FALA = 8
LIMITE_DA_FRASE = 15


def calibrar_microfone(reconhecedor: sr.Recognizer) -> None:
    """Calibra uma vez o nível de ruído para a sessão experimental."""
    print("Calibrando o microfone...")
    with sr.Microphone() as microfone:
        reconhecedor.adjust_for_ambient_noise(microfone, duration=0.8)


def gravar_frase(reconhecedor: sr.Recognizer) -> sr.AudioData:
    """Grava uma frase sem incluir esse tempo na medição da transcrição."""
    with sr.Microphone() as microfone:
        print("Fale uma frase...")
        return reconhecedor.listen(
            microfone,
            timeout=TIMEOUT_INICIO_FALA,
            phrase_time_limit=LIMITE_DA_FRASE,
        )


def main() -> None:
    reconhecedor = sr.Recognizer()

    try:
        print(f"Carregando modelo '{DEFAULT_MODEL_SIZE}'...")
        whisper = WhisperRecognizer()
        print("Modelo carregado.")
    except Exception as erro:
        print(f"Não foi possível carregar o modelo: {erro}")
        return

    try:
        calibrar_microfone(reconhecedor)
    except OSError as erro:
        print(f"Não foi possível acessar o microfone: {erro}")
        return

    while True:
        opcao = input('\nPressione ENTER para gravar ou digite "sair": ').strip()
        if opcao.casefold() == "sair":
            print("Teste encerrado.")
            break

        try:
            audio = gravar_frase(reconhecedor)
            texto, tempo = whisper.transcrever(audio)
            texto_normalizado = normalizar_texto(texto)
            wake_word, comando = detectar_wake_word(texto_normalizado)
            print(f'\nTexto reconhecido:\n"{texto}"')
            print(f'\nTexto normalizado:\n"{texto_normalizado}"')
            if wake_word is not None:
                print(f"\nWake word detectada:\n{wake_word}")
                print(f'\nComando:\n"{comando}"')
            else:
                print("\nWake word detectada:\nNenhuma")
            print(f"\nTempo de transcrição:\n{tempo:.2f} segundos")
        except sr.WaitTimeoutError:
            print("Nenhuma fala foi detectada. Tente novamente.")
        except OSError as erro:
            print(f"Não foi possível acessar o microfone: {erro}")
        except Exception as erro:
            print(f"Erro durante a transcrição: {erro}")


if __name__ == "__main__":
    main()
