"""Teste experimental de espera/ativação com faster-whisper."""

import speech_recognition as sr

from assistente import configurar_voz, executar_comando, falar
from speech.text_normalizer import normalizar_texto
from speech.wake_mode import EstadoWakeMode, WakeModeController
from speech.whisper_recognizer import DEFAULT_MODEL_SIZE, WhisperRecognizer
from test_whisper import LIMITE_DA_FRASE, calibrar_microfone


ACTIVE_TIMEOUT = 8
WAIT_TIMEOUT = 8


def gravar_frase(reconhecedor: sr.Recognizer, timeout: int) -> sr.AudioData:
    """Grava uma frase usando os mesmos limites do experimento Whisper."""
    with sr.Microphone() as microfone:
        return reconhecedor.listen(
            microfone,
            timeout=timeout,
            phrase_time_limit=LIMITE_DA_FRASE,
        )


def mostrar_transcricao(texto: str, normalizado: str, tempo: float) -> None:
    """Exibe os dados experimentais sem modificar o texto reconhecido."""
    print(f'\nTexto reconhecido:\n"{texto}"')
    print(f'\nTexto normalizado:\n"{normalizado}"')
    print(f"\nTempo de transcrição:\n{tempo:.2f} segundos")


def main() -> None:
    reconhecedor = sr.Recognizer()
    controlador = WakeModeController()

    try:
        print(f"Carregando modelo '{DEFAULT_MODEL_SIZE}'...")
        whisper = WhisperRecognizer()
        mecanismo_voz = configurar_voz()
        print("Modelo carregado.")
        calibrar_microfone(reconhecedor)
    except Exception as erro:
        print(f"Não foi possível iniciar o teste: {erro}")
        return

    print('\nHonda em modo de espera...\nDiga "Honda" para ativar.')
    print("[ESTADO] ESPERA")

    while True:
        timeout = (
            ACTIVE_TIMEOUT
            if controlador.estado is EstadoWakeMode.ATIVO
            else WAIT_TIMEOUT
        )
        if controlador.estado is EstadoWakeMode.ATIVO:
            print("Ouvindo comando...")

        try:
            audio = gravar_frase(reconhecedor, timeout)
            texto, tempo = whisper.transcrever(audio)
            texto_normalizado = normalizar_texto(texto)
            resultado = controlador.receber_texto(texto_normalizado)

            if resultado.ignorado:
                continue

            mostrar_transcricao(texto, texto_normalizado, tempo)
            if resultado.wake_word:
                print(f"\nWake word detectada: {resultado.wake_word}")

            if resultado.deve_responder:
                print("\n[ESTADO] ATIVO")
                falar(mecanismo_voz, "Sim?")
                # falar() é síncrona; a captura só começa após a voz terminar.
                continue

            if resultado.comando:
                print(f'\nComando:\n"{resultado.comando}"')
                continuar = executar_comando(resultado.comando, mecanismo_voz)
                controlador.voltar_para_espera()
                if not continuar:
                    break
                print("\n[ESTADO] ESPERA")
        except sr.WaitTimeoutError:
            if controlador.estado is EstadoWakeMode.ATIVO:
                controlador.voltar_para_espera()
                print("\n[ESTADO] ESPERA")
        except OSError as erro:
            print(f"Não foi possível acessar o microfone: {erro}")
        except Exception as erro:
            print(f"Erro durante o teste: {erro}")
            controlador.voltar_para_espera()
            print("\n[ESTADO] ESPERA")


if __name__ == "__main__":
    main()
