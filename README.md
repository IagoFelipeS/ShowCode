# ShowCode

Player de músicas a partir de uma pasta, feito em Python.

Você aponta para a pasta onde estão as suas músicas, o ShowCode lista tudo que encontrou e você toca, pausa e controla o volume. Funciona offline e não mexe nos seus arquivos — só lê.

## O que dá para fazer

- **Escolher a pasta** com as músicas (opcionalmente incluindo subpastas). A pasta fica guardada e abre sozinha na próxima vez.
- **Ver a lista** com título, artista e duração, lidos das tags dos arquivos. Sem tags, aparece o nome do arquivo.
- **Escolher a música**: dois cliques (ou Enter) na linha para tocar.
- **Tocar e pausar**, voltar e avançar para a música anterior/próxima, e parar.
- **Controlar o volume** pelo slider ou pelo teclado. O volume também fica guardado.
- **Avançar dentro da música** arrastando a barra de tempo.
- **Buscar** por título ou artista quando a pasta tem muita coisa.

Quando uma música termina, o player já emenda na próxima da pasta.

Formatos: MP3, WAV, FLAC, OGG, OPUS, M4A, AAC, WMA, AIFF.

## Instalação

Precisa de Python 3.10 ou mais novo.

```bash
pip install -r requirements.txt
```

No Linux, o Qt também precisa de algumas bibliotecas do sistema:

```bash
sudo apt install libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1 libxcb-cursor0
```

## Uso

```bash
python main.py
```

Clique em **Escolher pasta…**, selecione a pasta das músicas e dê dois cliques na que quiser tocar.

### Atalhos de teclado

| Atalho | O que faz |
| --- | --- |
| `Espaço` | Tocar / pausar |
| `Enter` | Tocar a música selecionada |
| `Ctrl` + `↑` / `↓` | Volume +5% / −5% |
| `Ctrl` + `→` / `←` | Avançar / voltar 5 segundos |
| `Ctrl+Shift` + `→` / `←` | Próxima / música anterior |
| `Ctrl+O` | Escolher pasta |
| `Ctrl+F` | Ir para a busca |
| `F5` | Reler a pasta |

## Onde ficam as preferências

Em `~/.showcode/config.json` — guarda apenas a última pasta, o volume e se inclui subpastas. Apagar esse arquivo volta tudo ao padrão.

## Desenvolvimento

```bash
pip install pytest
python -m pytest tests/
```

Estrutura:

- `showcode/library.py` — varredura da pasta e leitura das tags (mutagen)
- `showcode/settings.py` — preferências em JSON
- `showcode/ui/main_window.py` — janela, lista e ligação com o QMediaPlayer
- `showcode/ui/player_bar.py` — barra de controles (play/pause, tempo, volume)
- `showcode/ui/theme.py` — tema escuro
- `tests/` — testes da varredura, das preferências e da interface
