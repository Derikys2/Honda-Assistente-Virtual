"""Normalização de linguagem para experimentos de reconhecimento da Honda."""

import re


# Formas reconhecidas são convertidas para uma representação canônica.
EQUIVALENCIAS = {
    "download": "downloads",
    "abri": "abrir",
    "abra": "abrir",
    "abre": "abrir",
    "desligue": "desligar",
    "pesquise": "pesquisar",
    "procure": "pesquisar",
    "buscar": "pesquisar",
    "busque": "pesquisar",
    "aumente": "aumentar",
    "diminua": "diminuir",
}


def normalizar_texto(texto: str) -> str:
    """Limpa o texto e aplica equivalências sem descartar outras palavras."""
    texto_limpo = texto.casefold()
    texto_limpo = re.sub(r"[^\w\s]", " ", texto_limpo, flags=re.UNICODE)
    palavras = texto_limpo.split()
    palavras_normalizadas = [EQUIVALENCIAS.get(palavra, palavra) for palavra in palavras]
    return " ".join(palavras_normalizadas)
