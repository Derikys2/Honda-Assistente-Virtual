"""Assistente virtual simples para Windows, controlado por voz."""

import re
import os
import shutil
import subprocess
import unicodedata
import webbrowser
import winreg
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

import pyttsx3
import speech_recognition as sr
from pycaw.pycaw import AudioUtilities


IDIOMA = "pt-BR"
PALAVRA_ATIVACAO = "honda"
MESES = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)
DIAS_SEMANA = (
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo",
)

# Variações simples ficam centralizadas para facilitar futuras manutenções.
COMANDOS_ENCERRAR = {"encerrar", "desligar", "desligue", "fechar", "sair", "finalizar"}
COMANDOS_HORA = {
    "que horas sao",
    "qual e a hora",
    "qual e o horario",
    "qual o horario",
    "me diga as horas",
}
COMANDOS_DATA = {
    "que dia e hoje",
    "qual e a data de hoje",
    "qual a data de hoje",
    "me diga a data de hoje",
}
COMANDOS_VOLUME = {
    "aumentar": {"aumente o volume", "aumentar o volume", "suba o volume"},
    "diminuir": {"diminua o volume", "diminuir o volume", "baixe o volume"},
    "silenciar": {"silencie", "silenciar", "coloque no mudo"},
    "ativar": {"tire do mudo", "tirar do mudo", "ative o som"},
}
COMANDOS_PROGRAMAS = {
    "discord": {"abrir discord", "abra o discord", "iniciar discord"},
    "spotify": {"abrir spotify", "abra o spotify", "iniciar spotify"},
    "bloco de notas": {
        "abrir bloco de notas",
        "abra o bloco de notas",
        "iniciar bloco de notas",
    },
    "calculadora": {"abrir calculadora", "abra a calculadora", "iniciar calculadora"},
    "visual studio code": {
        "abrir visual studio code",
        "abra o visual studio code",
        "abrir vs code",
        "abra o vs code",
    },
}
COMANDOS_PASTAS = {
    "downloads": {
        "abrir downloads",
        "abra downloads",
        "abrir a pasta downloads",
        "abra a pasta de downloads",
    },
    "documentos": {
        "abrir documentos",
        "abra documentos",
        "abrir a pasta documentos",
        "abra a pasta de documentos",
    },
    "área de trabalho": {
        "abrir area de trabalho",
        "abra a area de trabalho",
        "abrir a pasta area de trabalho",
        "abra a pasta da area de trabalho",
    },
}


def normalizar_texto(texto: str) -> str:
    """Remove acentos e diferenças entre maiúsculas e minúsculas."""
    texto_sem_acentos = unicodedata.normalize("NFD", texto.casefold())
    return "".join(
        caractere
        for caractere in texto_sem_acentos
        if unicodedata.category(caractere) != "Mn"
    ).strip()


def extrair_comando_ativado(frase: str) -> str | None:
    """Remove 'Honda' da frase ou retorna None quando não há ativação."""
    frase_normalizada = normalizar_texto(frase)
    ativacao = re.search(rf"\b{re.escape(PALAVRA_ATIVACAO)}\b", frase_normalizada)

    if ativacao is None:
        return None

    # Remove somente a palavra de ativação e interpreta o restante da frase.
    comando = re.sub(
        rf"\b{re.escape(PALAVRA_ATIVACAO)}\b", "", frase_normalizada, count=1
    )
    return comando.strip(" ,.!?;:-")


def configurar_voz() -> pyttsx3.Engine:
    """Configura o mecanismo de fala e tenta selecionar uma voz em português."""
    mecanismo = pyttsx3.init()
    mecanismo.setProperty("rate", 180)

    for voz in mecanismo.getProperty("voices"):
        dados_voz = f"{voz.id} {voz.name} {getattr(voz, 'languages', '')}"
        if "portugu" in normalizar_texto(dados_voz) or "pt-br" in dados_voz.lower():
            mecanismo.setProperty("voice", voz.id)
            break

    return mecanismo


def falar(mecanismo: pyttsx3.Engine, mensagem: str) -> None:
    """Mostra a resposta e a reproduz, de forma síncrona, na mesma instância."""
    print(f"Assistente: {mensagem}")
    try:
        # Mantém a fala na fila até o loop iniciar (workaround para pyttsx3/SAPI5).
        mecanismo.proxy.setBusy(True)
        mecanismo.say(mensagem)
        mecanismo.runAndWait()
    except Exception as erro:
        # Uma falha isolada da voz não deve encerrar o loop do assistente.
        print(f"Falha na resposta de voz: {erro}")


def testar_voz(mecanismo: pyttsx3.Engine) -> None:
    """Permite testar o mecanismo diretamente, sem usar o microfone."""
    falar(mecanismo, "Teste de voz da Honda")


def configurar_reconhecedor() -> sr.Recognizer:
    """Equilibra agilidade com tempo suficiente para completar cada frase."""
    reconhecedor = sr.Recognizer()
    reconhecedor.pause_threshold = 0.8
    reconhecedor.non_speaking_duration = 0.5
    reconhecedor.phrase_threshold = 0.3
    return reconhecedor


def calibrar_microfone(
    reconhecedor: sr.Recognizer, mecanismo: pyttsx3.Engine
) -> None:
    """Mede o ruído ambiente uma única vez durante a inicialização."""
    try:
        print("Calibrando o microfone...")
        with sr.Microphone() as microfone:
            reconhecedor.adjust_for_ambient_noise(microfone, duration=0.7)
    except OSError as erro:
        # O loop continuará tentando acessar o microfone sem encerrar o programa.
        falar(mecanismo, f"Não foi possível calibrar o microfone: {erro}")


def ouvir_comando(
    reconhecedor: sr.Recognizer, mecanismo: pyttsx3.Engine
) -> str | None:
    """Escuta o microfone e converte a fala em texto."""
    try:
        with sr.Microphone() as microfone:
            print("\nOuvindo...")
            audio = reconhecedor.listen(microfone, timeout=8, phrase_time_limit=10)

        comando = reconhecedor.recognize_google(audio, language=IDIOMA)
        print(f"Você disse: {comando}")
        return comando
    except sr.WaitTimeoutError:
        print("Nenhum comando foi ouvido. Tentando novamente...")
    except sr.UnknownValueError:
        print("Não consegui entender. Tente novamente.")
    except sr.RequestError as erro:
        falar(mecanismo, f"Não foi possível acessar o serviço de reconhecimento: {erro}")
    except OSError as erro:
        falar(mecanismo, f"Não foi possível acessar o microfone: {erro}")

    return None


def pesquisar_google(comando: str, mecanismo: pyttsx3.Engine) -> bool:
    """Extrai uma pesquisa genérica e abre os resultados do Google."""
    padrao = r"(?:pesquise|pesquisar|procure|buscar|busque)\s+(?:(?:no google\s+)?por\s+)?(.+)$"
    resultado = re.fullmatch(padrao, comando)
    if resultado is None:
        return False

    termo = resultado.group(1).strip()
    falar(mecanismo, f"Pesquisando por {termo}.")
    webbrowser.open(f"https://www.google.com/search?{urlencode({'q': termo})}")
    return True


def pesquisar_youtube(comando: str, mecanismo: pyttsx3.Engine) -> bool:
    """Extrai uma pesquisa e abre a página de resultados do YouTube."""
    padrao = r"(?:pesquise|pesquisar|procure|buscar|busque)\s+no youtube(?:\s+por)?\s+(.+)$"
    resultado = re.fullmatch(padrao, comando)
    if resultado is None:
        return False

    termo = resultado.group(1).strip()
    falar(mecanismo, f"Pesquisando no YouTube por {termo}.")
    parametros = urlencode({"search_query": termo})
    webbrowser.open(f"https://www.youtube.com/results?{parametros}")
    return True


def procurar_no_registro(executavel: str) -> Path | None:
    """Procura um aplicativo registrado no recurso App Paths do Windows."""
    chave = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{executavel}"
    for raiz in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(raiz, chave) as registro:
                caminho, _ = winreg.QueryValueEx(registro, None)
                caminho = Path(os.path.expandvars(caminho))
                if caminho.exists():
                    return caminho
        except OSError:
            continue
    return None


def localizar_programa(executaveis: tuple[str, ...], caminhos: tuple[Path, ...]) -> Path | None:
    """Localiza um programa pelo PATH, registro ou pastas do usuário."""
    for executavel in executaveis:
        encontrado = shutil.which(executavel)
        if encontrado:
            return Path(encontrado)

        encontrado_registro = procurar_no_registro(executavel)
        if encontrado_registro:
            return encontrado_registro

    return next((caminho for caminho in caminhos if caminho.exists()), None)


def abrir_programa(nome: str, mecanismo: pyttsx3.Engine) -> None:
    """Localiza e inicia um programa do Windows sem usar usuário fixo."""
    local_app_data = Path(os.environ.get("LOCALAPPDATA", ""))
    app_data = Path(os.environ.get("APPDATA", ""))

    programas = {
        "calculadora": (("calc.exe",), ()),
        "bloco de notas": (("notepad.exe",), ()),
        "visual studio code": (
            ("code.exe", "Code.exe"),
            (local_app_data / "Programs" / "Microsoft VS Code" / "Code.exe",),
        ),
        "spotify": (
            ("Spotify.exe",),
            (
                app_data / "Spotify" / "Spotify.exe",
                local_app_data / "Microsoft" / "WindowsApps" / "Spotify.exe",
            ),
        ),
    }

    try:
        if nome == "discord":
            atualizador = local_app_data / "Discord" / "Update.exe"
            if not atualizador.exists():
                falar(mecanismo, "O Discord não foi encontrado neste computador.")
                return
            subprocess.Popen([str(atualizador), "--processStart", "Discord.exe"])
        else:
            executaveis, caminhos = programas[nome]
            programa = localizar_programa(executaveis, caminhos)
            if programa is None:
                falar(mecanismo, f"O {nome} não foi encontrado neste computador.")
                return
            subprocess.Popen([str(programa)])
        falar(mecanismo, f"Abrindo {nome}.")
    except (OSError, KeyError) as erro:
        falar(mecanismo, f"Não consegui abrir {nome}: {erro}")


def controlar_volume(acao: str, mecanismo: pyttsx3.Engine) -> None:
    """Altera o volume mestre do dispositivo de áudio padrão do Windows."""
    try:
        volume = AudioUtilities.GetSpeakers().EndpointVolume
        if acao == "aumentar":
            novo_volume = min(1.0, volume.GetMasterVolumeLevelScalar() + 0.1)
            volume.SetMasterVolumeLevelScalar(novo_volume, None)
            falar(mecanismo, f"Volume em {round(novo_volume * 100)} por cento.")
        elif acao == "diminuir":
            novo_volume = max(0.0, volume.GetMasterVolumeLevelScalar() - 0.1)
            volume.SetMasterVolumeLevelScalar(novo_volume, None)
            falar(mecanismo, f"Volume em {round(novo_volume * 100)} por cento.")
        elif acao == "silenciar":
            volume.SetMute(1, None)
            falar(mecanismo, "Áudio silenciado.")
        elif acao == "ativar":
            volume.SetMute(0, None)
            falar(mecanismo, "Áudio ativado.")
    except Exception as erro:
        falar(mecanismo, f"Não consegui alterar o volume: {erro}")


def obter_pasta_usuario(nome: str) -> Path | None:
    """Obtém pastas pessoais, inclusive quando redirecionadas pelo Windows."""
    valores_registro = {
        "downloads": "{374DE290-123F-4565-9164-39C4925E467B}",
        "documentos": "Personal",
        "área de trabalho": "Desktop",
    }
    chave = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, chave) as registro:
            caminho, _ = winreg.QueryValueEx(registro, valores_registro[nome])
        pasta = Path(os.path.expandvars(caminho))
        return pasta if pasta.exists() else None
    except (OSError, KeyError):
        return None


def abrir_pasta(nome: str, mecanismo: pyttsx3.Engine) -> None:
    """Abre uma pasta pessoal no Explorador de Arquivos."""
    pasta = obter_pasta_usuario(nome)
    if pasta is None:
        falar(mecanismo, f"Não encontrei a pasta {nome}.")
        return
    try:
        os.startfile(pasta)
        falar(mecanismo, f"Abrindo {nome}.")
    except OSError as erro:
        falar(mecanismo, f"Não consegui abrir {nome}: {erro}")


def informar_horario(
    mecanismo: pyttsx3.Engine, momento: datetime | None = None
) -> None:
    """Fala o horário atual em uma frase natural, sem usar dois-pontos."""
    agora = momento or datetime.now()
    palavra_hora = "hora" if agora.hour == 1 else "horas"
    palavra_minuto = "minuto" if agora.minute == 1 else "minutos"
    falar(
        mecanismo,
        f"Agora são {agora.hour} {palavra_hora} e {agora.minute} {palavra_minuto}.",
    )


def informar_data(
    mecanismo: pyttsx3.Engine, momento: datetime | None = None
) -> None:
    """Informa a data atual em português do Brasil."""
    hoje = momento or datetime.now()
    dia_semana = DIAS_SEMANA[hoje.weekday()]
    falar(
        mecanismo,
        f"Hoje é {dia_semana}, {hoje.day} de {MESES[hoje.month - 1]} de {hoje.year}.",
    )


def corresponde(comando: str, variacoes: set[str]) -> bool:
    """Verifica se o comando corresponde a uma das variações cadastradas."""
    return any(variacao in comando for variacao in variacoes)


def executar_comando_mapeado(
    comando: str, mecanismo: pyttsx3.Engine
) -> bool:
    """Executa comandos organizados nas tabelas de programas, pastas e volume."""
    for programa, variacoes in COMANDOS_PROGRAMAS.items():
        if corresponde(comando, variacoes):
            abrir_programa(programa, mecanismo)
            return True

    for pasta, variacoes in COMANDOS_PASTAS.items():
        if corresponde(comando, variacoes):
            abrir_pasta(pasta, mecanismo)
            return True

    for acao, variacoes in COMANDOS_VOLUME.items():
        if corresponde(comando, variacoes):
            controlar_volume(acao, mecanismo)
            return True

    return False


def executar_comando(comando: str, mecanismo: pyttsx3.Engine) -> bool:
    """Executa um comando. Retorna False quando o assistente deve encerrar."""
    comando = normalizar_texto(comando)

    if pesquisar_youtube(comando, mecanismo):
        pass
    elif pesquisar_google(comando, mecanismo):
        pass
    elif corresponde(comando, {"abrir google", "abra o google"}):
        falar(mecanismo, "Abrindo o Google.")
        webbrowser.open("https://www.google.com")
    elif corresponde(comando, {"abrir youtube", "abra o youtube"}):
        falar(mecanismo, "Abrindo o YouTube.")
        webbrowser.open("https://www.youtube.com")
    elif executar_comando_mapeado(comando, mecanismo):
        pass
    elif corresponde(comando, COMANDOS_DATA):
        informar_data(mecanismo)
    elif corresponde(comando, COMANDOS_HORA):
        informar_horario(mecanismo)
    elif corresponde(comando, COMANDOS_ENCERRAR):
        falar(mecanismo, "Até logo!")
        return False
    else:
        falar(mecanismo, "Não consegui entender o comando.")

    return True


def main() -> None:
    """Mantém o assistente ativo até receber o comando de encerramento."""
    reconhecedor = configurar_reconhecedor()
    mecanismo = configurar_voz()
    calibrar_microfone(reconhecedor, mecanismo)

    falar(mecanismo, "Assistente iniciado. Diga Honda antes do comando.")

    continuar = True
    while continuar:
        frase = ouvir_comando(reconhecedor, mecanismo)
        if frase:
            comando = extrair_comando_ativado(frase)
            if comando is not None:
                continuar = executar_comando(comando, mecanismo)


if __name__ == "__main__":
    main()
