# Nova Netflix-style — Skin Kodi

Skin independente para Kodi, com estética contemporânea de streaming: destaque cinematográfico, navegação, fileiras de biblioteca e páginas de conteúdo.

## Instalar pelo site no Kodi

O site publica os dois arquivos ZIP diretamente na raiz para que o navegador HTTP do Kodi consiga listá-los.

1. Abra **Sistema → Gestor de arquivos → Adicionar origem**.
2. Digite `https://skinmteam.github.io/skin.nova/` e dê o nome `NOVA`.
3. Abra **Add-ons → Instalar de um arquivo ZIP**.
4. Entre na origem `NOVA` e selecione `repository.nova-1.0.3.zip`.
5. Aguarde a confirmação do repositório.
6. Abra **Instalar do repositório → Nova Repository → Aparência → Nova Netflix-style** e instale a skin.
7. O ZIP direto `skin.nova.netflix-0.2.3.zip` também fica na raiz para instalação manual; o caminho recomendado é usar o catálogo interno.

## Compatibilidade

A versão 0.2.3 exige `xbmc.gui 5.14.0`, a ABI mínima da linha Kodi Leia (18). As linhas Matrix (19), Nexus (20) e posteriores mantêm compatibilidade retroativa com essa ABI. Os testes de manifesto e empacotamento são executados pelo verificador oficial do Kodi nas linhas Leia, Matrix e Nexus. Isso não substitui o teste de funcionamento gráfico no aparelho.

## Atualizações automáticas do site

Cada atualização enviada para `skin.nova.netflix/` aciona o GitHub Actions. O pipeline gera os ZIPs reais, monta o catálogo Kodi, confere os caminhos e checksums, valida os pacotes com o verificador oficial e publica o resultado no GitHub Pages.

## Formato da listagem

A página inicial é uma listagem simples compatível com o leitor HTTP do Kodi: o texto visível de cada link é idêntico ao nome do arquivo no `href`. Os dois ZIPs ficam diretamente na raiz publicada.

## Licença

GPL-2.0-or-later.
