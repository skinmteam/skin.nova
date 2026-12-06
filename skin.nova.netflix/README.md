# NOVA Repository — Kodi

A página pública do projeto oferece **um único ZIP de instalação**:

`repository.nova-1.0.4.zip`

Página: https://skinmteam.github.io/skin.nova/

## Instalar a Visocinevs 1.0.6 (publicada no catálogo Nexus/Omega)

Mantenha habilitado o **Kodi Add-on Repository** oficial. Ele é necessário para que o Kodi localize os scrapers TMDb e suas dependências transitivas.

1. Se o NOVA Repository 1.0.9 antigo estiver instalado, desinstale-o em Add-ons → Meus add-ons → Repositórios de add-ons.
2. Baixe o único ZIP da página: `repository.nova-1.0.4.zip`.
3. Abra Add-ons → Instalar de um arquivo ZIP e selecione esse arquivo.
4. Acesse Add-ons → Instalar do repositório → **NOVA Repository** → Aparência → Skin.
5. Escolha **Visocinevs 1.0.6** e pressione Instalar.

O ZIP de repositório é o instalador inicial. Depois que o repositório estiver registrado, o Kodi baixa a skin e instala automaticamente suas dependências obrigatórias, desde que os repositórios correspondentes estejam habilitados.

## Dependências TMDb

A Visocinevs 1.0.6 declara no próprio `addon.xml`:

- `metadata.themoviedb.org.python >= 3.3.0` — The Movie Database Python, scraper de filmes.
- `metadata.tvshows.themoviedb.org.python >= 1.7.14` — TMDb TV Shows, scraper de séries.

São scrapers oficiais mantidos pela Team Kodi e publicados no **Kodi Add-on Repository**. O gerenciador do Kodi instala esses complementos e também resolve as dependências transitivas indicadas pelos respectivos manifestos (por exemplo, `xbmc.python`, `xbmc.metadata` e módulos adicionais quando exigidos pela versão do scraper).

O NOVA Repository não contém cópias paralelas dos scrapers oficiais nem das APIs internas do Kodi. Isso evita duplicar complementos e permite que o Kodi escolha os pacotes compatíveis com Nexus, Omega ou Piers. A página e os catálogos são gerados novamente após cada publicação validada da skin.

## Compatibilidade do Kodi

- Kodi Nexus 20: `xbmc.gui 5.16.0`
- Kodi Omega 21 / Piers 22: `xbmc.gui 5.17.0`

## Publicação

A página principal oferece somente `repository.nova-1.0.4.zip`. Os catálogos, checksums e pacotes da skin ficam nos diretórios de dados do repositório; os scrapers TMDb são baixados pelo Kodi a partir do repositório oficial.

## Fontes

- Site e instalador: https://skinmteam.github.io/skin.nova/
- Repositório fonte: https://github.com/skinmteam/skin.nova.cine
- Catálogo Nexus: https://skinmteam.github.io/skin.nova/nexus/addons.xml
- Catálogo Omega: https://skinmteam.github.io/skin.nova/omega/addons.xml
