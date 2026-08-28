# ShowCode

Organizador de músicas para shows de patinação, feito 100% em Python.

Administrar as músicas de um show de patinação é complicado: cada número tem um atleta ou grupo, uma música com pontos de corte e fade específicos, e a ordem da apresentação muda o tempo todo. O ShowCode centraliza tudo isso em um aplicativo desktop simples.

## Funcionalidades

- **Biblioteca de músicas**: importe arquivos de áudio (MP3, WAV, FLAC, OGG, M4A...) com leitura automática de título, artista e duração, ou cadastre manualmente. Organize por categoria e busque por título/artista.
- **Shows**: crie shows com data e local, monte a ordem dos números (atleta/grupo + música) e reordene livremente com os botões Subir/Descer.
- **Cortes e fades**: defina para cada número o ponto de início e fim do corte da música e os tempos de fade in/out. A duração efetiva de cada número e a duração total do show são calculadas automaticamente.
- **Exportação**: gere a ordem do show em **PDF** ou **Excel** para entregar à equipe técnica de som.

Os dados ficam em um banco SQLite local (`~/.showcode/showcode.db`) — funciona 100% offline.

## Instalação

Requer Python 3.10+.

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

1. Na aba **Biblioteca de músicas**, importe seus arquivos de áudio.
2. Na aba **Shows**, crie um show e adicione os números (atleta + música).
3. Dê dois cliques em um número para definir cortes e fades.
4. Use **Exportar PDF/Excel** para gerar a lista final do show.

## Desenvolvimento

```bash
pip install pytest
python -m pytest tests/
```

Estrutura:

- `showcode/db.py` — modelos (SQLAlchemy) e banco SQLite
- `showcode/services/` — regras de negócio (biblioteca, shows, exportação)
- `showcode/ui/` — interface desktop (PySide6/Qt)
- `tests/` — testes de serviços e smoke test da interface
