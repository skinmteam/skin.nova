# NOVA — Skin cinematográfica para Kodi

NOVA é uma skin independente para Kodi, com navegação por controle remoto, menu lateral, destaque de conteúdo e fileiras de biblioteca.

## Instalação: somente o ZIP do repositório

O único ZIP que aparece na página principal é o bootstrap do repositório:

`repository.nova-1.0.4.zip`

1. No Kodi, abra **Sistema → Gestor de arquivos → Adicionar origem**.
2. Use `https://skinmteam.github.io/skin.nova/` e dê o nome `NOVA`.
3. Abra **Add-ons → Instalar de um arquivo ZIP → NOVA**.
4. Selecione `repository.nova-1.0.4.zip`.
5. Depois abra **Instalar do repositório → NOVA Repository → Aparência → NOVA Netflix-style**.
6. Instale a skin pelo catálogo interno do Kodi.

A skin continua sendo um ZIP real, mas fica dentro da estrutura do repositório. Ela não é publicada como segundo ZIP na página inicial.

## Fontes e tamanho das letras

A NOVA oferece três conjuntos de fontes: **NOVA Roboto**, **NOVA Arial** e **NOVA Grande**. Para escolher:

**Configurações do Kodi → Interface → Skin → Fontes**

O conjunto Roboto inclui Roboto Thin, distribuída com licença Apache 2.0. A opção Arial utiliza a fonte do próprio Kodi. A opção Grande aumenta os tamanhos das letras para facilitar a leitura na TV.

## Cores

A skin oferece temas **Vermelho**, **Azul**, **Roxo**, **Verde** e **Dourado**.

Para escolher: **Configurações do Kodi → Interface → Skin → Cores**.

## Biblioteca e TMDb

A home da NOVA lê as informações que já estão na biblioteca do Kodi: título, ano, gênero, classificação, sinopse, pôster e fanart. A skin não chama a API do TMDb diretamente e não precisa de uma chave de API.

Para preencher a biblioteca com dados TMDb, configure o provedor de informações ao definir o conteúdo das pastas de filmes e séries:

- Filmes: **The Movie Database Python** (quando disponível para sua versão do Kodi).
- Séries: **TMDb TV Shows** (quando disponível para sua versão do Kodi).

Depois de atualizar a biblioteca, as capas e sinopses importadas pelo Kodi aparecerão nas fileiras da home. A disponibilidade de cada scraper depende da versão do Kodi instalada.

## Design

A interface utiliza padrões de navegação de TV recentes: menu lateral, área de destaque com arte e sinopse, ações de reprodução e fileiras de conteúdo. O layout é original da NOVA e usa somente o conteúdo e as artes existentes na biblioteca do usuário.

## Atualizações

Cada alteração em `skin.nova.netflix/` aciona o GitHub Actions. O processo recompõe a skin, o catálogo e o ZIP do repositório, valida os arquivos e publica o site no GitHub Pages. O site público mantém somente o ZIP bootstrap na raiz; a skin e seus metadados ficam dentro do datadir do repositório.

## Compatibilidade

A dependência mínima declarada é `xbmc.gui 5.14.0`. Os manifestos são verificados contra os esquemas Kodi Leia, Matrix e Nexus. A validação de pacotes não substitui o teste de navegação e reprodução no aparelho.

## Licenças

Código da skin: GPL-2.0-or-later. Roboto Thin: Apache License 2.0; a licença é incluída em `fonts/roboto_license.txt`.
