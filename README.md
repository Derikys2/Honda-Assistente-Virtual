# Honda — Assistente virtual para Windows

Honda é um assistente virtual em Python para Windows, controlado por voz em
português do Brasil. O programa permanece ouvindo o microfone e só interpreta
uma frase quando ela contém a palavra de ativação `Honda`.

O texto reconhecido e as respostas são mostrados no terminal para depuração. As
respostas destinadas ao usuário também são reproduzidas usando a voz instalada
no Windows.

## Funcionalidades atuais

- Reconhecimento de comandos em português do Brasil.
- Palavra de ativação `Honda`.
- Respostas por voz com `pyttsx3`.
- Pesquisas dinâmicas no Google e no YouTube.
- Abertura de sites, aplicativos e pastas pessoais do Windows.
- Controle do volume mestre e do estado de mudo.
- Respostas naturais de data, dia da semana e horário.
- Variações naturais para diversos comandos.
- Tratamento de timeout, falhas do microfone e erros de reconhecimento sem
  encerrar o assistente.

## Requisitos

- Windows 10 ou Windows 11.
- Python 3.10 ou mais recente.
- Microfone configurado e autorizado nas configurações de privacidade do
  Windows.
- Conexão com a internet para o serviço de reconhecimento de voz.
- Um navegador padrão configurado.

Discord, Spotify e Visual Studio Code são opcionais. Quando um aplicativo
solicitado não é encontrado, a Honda informa o problema e continua funcionando.

## Instalação

Abra o PowerShell na pasta do projeto e crie o ambiente virtual:

```powershell
python -m venv .venv
```

Instale as dependências usando diretamente o Python do ambiente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Execução

No Explorador de Arquivos, dê dois cliques em `Iniciar Assistente.bat`.

Também é possível iniciar pelo PowerShell:

```powershell
.\.venv\Scripts\python.exe .\assistente.py
```

Para executar os testes sem usar o microfone:

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_assistente.py
```

## Comandos disponíveis

Todos os comandos devem incluir a palavra `Honda`.

### Sites e pesquisas

- `Honda, abrir Google`
- `Honda, abrir YouTube`
- `Honda, pesquise por Python`
- `Honda, pesquise no Google por estruturas de dados`
- `Honda, procure RTX 5060`
- `Honda, pesquise no YouTube curso de Python`
- `Honda, procure no YouTube músicas para estudar`

Pesquisas também aceitam verbos como `pesquisar`, `buscar` e `busque`.

### Aplicativos

- `Honda, abrir Discord`
- `Honda, abrir Spotify`
- `Honda, abrir Bloco de Notas`
- `Honda, abrir calculadora`
- `Honda, abrir Visual Studio Code`
- `Honda, abrir VS Code`

### Volume

- `Honda, aumente o volume`
- `Honda, diminua o volume`
- `Honda, silencie`
- `Honda, tire do mudo`

### Pastas pessoais

- `Honda, abrir Downloads`
- `Honda, abrir Documentos`
- `Honda, abrir Área de Trabalho`

Também são aceitas formas como `abra downloads` e `abra a pasta de downloads`.

### Data e horário

- `Honda, que horas são?`
- `Honda, qual é o horário?`
- `Honda, que dia é hoje?`
- `Honda, qual é a data de hoje?`
## Problemas conhecidos

* ~~As respostas de data e horário podem ser exibidas corretamente no terminal sem serem reproduzidas por voz em algumas situações.~~ **Resolvido.**
* O reconhecimento de voz pode ocasionalmente interpretar uma frase de forma incompleta ou incorreta, principalmente em ambientes com ruído.
* O tempo de resposta pode variar dependendo da conexão com a internet, já que o reconhecimento de voz atual utiliza um serviço online.

> Esta seção será atualizada conforme novos problemas forem identificados e corrigidos durante o desenvolvimento da Honda.


### Encerramento

- `Honda, encerrar`
- `Honda, desligar`
- `Honda, desligue`
- `Honda, fechar`
- `Honda, sair`
- `Honda, finalizar`

Frases sem a palavra `Honda` são ignoradas silenciosamente.

## Status do projeto

Este projeto ainda está em desenvolvimento. Novas funcionalidades e melhorias
de estabilidade poderão ser adicionadas em versões futuras.

## Experimento com faster-whisper

A versão em desenvolvimento inclui um reconhecedor experimental separado da
Honda principal. Ele carrega o modelo `small` uma vez e permite transcrever
várias frases em português usando o microfone:

```powershell
.\.venv\Scripts\python.exe .\test_whisper.py
```

O texto completo reconhecido e o tempo exclusivo da transcrição são exibidos no
terminal. O tamanho do modelo pode ser alterado pela constante
`DEFAULT_MODEL_SIZE` em `speech/whisper_recognizer.py`. Esse experimento ainda
não substitui o reconhecimento usado pelo assistente.

Para testar experimentalmente os estados de espera e ativação:

```powershell
.\.venv\Scripts\python.exe .\test_wake_mode.py
```

O timeout do modo ativo pode ser alterado pela constante `ACTIVE_TIMEOUT` no
próprio script. Esse modo também permanece separado da inicialização oficial.
