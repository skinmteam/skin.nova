# Nova Netflix-style — Skin Kodi

Skin independente para Kodi, com estética contemporânea de streaming: destaque cinematográfico, navegação, fileiras de biblioteca e páginas de conteúdo. Código e arte próprios, sem copiar assets proprietários.

## Instalar pelo site no Kodi

O site publica os dois arquivos ZIP diretamente na raiz para que o navegador HTTP do Kodi consiga listá-los.

1. Abra **Sistema → Gestor de arquivos → Adicionar origem**.
2. Digite `https://skinmteam.github.io/skin.nova/` e dê o nome `NOVA`.
3. Abra **Add-ons → Instalar de um arquivo ZIP**.
4. Entre na origem `NOVA` e selecione `repository.nova-1.0.2.zip`.
5. Depois, abra **Instalar do repositório → Nova Repository → Aparência → Nova Netflix-style** e instale a skin.
6. O ZIP direto `skin.nova.netflix-0.2.2.zip` também fica disponível na raiz para instalação manual, mas o caminho recomendado é instalar pelo repositório.

## Atualizações automáticas do site

Cada atualização enviada para `skin.nova.netflix/` aciona o GitHub Actions. Ele gera os ZIPs reais, monta o catálogo Kodi, valida os caminhos e os checksums e publica o resultado no GitHub Pages. O site não depende de copiar ZIP manualmente.

## Formato da listagem

A página inicial foi preparada para o leitor HTTP do Kodi: o texto visível de cada link é idêntico ao nome do arquivo no endereço `href`. Os dois ZIPs ficam diretamente na raiz publicada, e não apenas dentro de pastas do GitHub.

## Compatibilidade

A skin declara `xbmc.gui 5.15.0`, a versão usada na linha Kodi Matrix (19). Essa é uma dependência mínima, não uma declaração de versão exata do Kodi; versões posteriores mantêm compatibilidade com essa ABI.

## Licença

GPL-2.0-or-later.
