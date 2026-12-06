# NOVA Repository — Kodi

A página pública do projeto oferece **um único ZIP de instalação**:

`repository.nova-1.0.4.zip`

Página: https://skinmteam.github.io/skin.nova/

## Instalar a Visocinevs

1. No Kodi, habilite **Fontes desconhecidas** em Configurações → Sistema → Add-ons.
2. Baixe o único ZIP da página: `repository.nova-1.0.4.zip`.
3. Abra Add-ons → Instalar de um arquivo ZIP e selecione esse arquivo.
4. Acesse Add-ons → Instalar do repositório → **NOVA Repository** → Aparência → Skin.
5. Escolha **Visocinevs 1.0.5** e pressione Instalar.

O ZIP de repositório é o instalador inicial. Depois que o repositório estiver registrado, o Kodi baixa a skin e instala automaticamente as dependências declaradas, desde que estejam disponíveis no catálogo selecionado. O ZIP não é um instalador offline que contém o Kodi nem componentes internos do aplicativo.

## Dependência e catálogo

A Visocinevs depende de `xbmc.gui`, que é parte do Kodi. Não é um ZIP de terceiro e não deve ser duplicado no site. Os catálogos Nexus e Omega/Piers fornecem o manifesto ABI correspondente e os pacotes de add-ons publicados.

- Kodi Nexus 20: `xbmc.gui 5.16.0`
- Kodi Omega 21 / Piers 22: `xbmc.gui 5.17.0`

O fluxo de publicação monta o site com o ZIP do repositório na raiz, os catálogos e seus checksums, e os pacotes listados nos catálogos. A página principal não oferece ZIP antigo da skin NOVA Netflix-style nem um segundo ZIP de skin.

## Fontes

- Site e instalador: https://skinmteam.github.io/skin.nova/
- Repositório fonte: https://github.com/skinmteam/skin.nova.cine
- Catálogo Nexus: https://skinmteam.github.io/skin.nova/nexus/addons.xml
- Catálogo Omega: https://skinmteam.github.io/skin.nova/omega/addons.xml
