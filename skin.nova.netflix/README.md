# NOVA — Skin de cinema para Kodi

A NOVA é uma skin original com navegação de TV, destaque de mídia, categorias personalizadas e fileiras de biblioteca.

## Instalação — um único ZIP

O único ZIP que aparece na página principal é o instalador do repositório:

`repository.nova-1.0.9.zip`

1. No Kodi, abra **Sistema → Gestor de arquivos → Adicionar origem**.
2. Informe `https://skinmteam.github.io/skin.nova/` e dê o nome `NOVA`.
3. Abra **Add-ons → Instalar de um arquivo ZIP → NOVA**.
4. Instale `repository.nova-1.0.9.zip`.
5. Abra **Add-ons → Instalar do repositório → NOVA Repository → Olhar e sentir → NOVA Netflix-style 0.4.4**.
6. A skin é listada pelo catálogo https://skinmteam.github.io/skin.nova/addons.xml. O ZIP fica em /skin.nova.netflix/ e não aparece como segundo ZIP na página principal.
7. Para atualizar o catálogo depois de uma publicação, abra **Add-ons → Meus add-ons → Repositórios de add-ons → NOVA Repository**, abra o menu de contexto e selecione **Verificar atualizações**.

### Se o repositório aparecer vazio (somente “..”)

1. Volte ao navegador de add-ons e abra **Meus add-ons → Repositórios de add-ons → NOVA Repository**.
2. Desative o repositório, feche o Kodi e abra novamente.
3. Reative o NOVA Repository e escolha **Verificar atualizações**.
4. Se continuar vazio, reinstale o instalador atualizado **repository.nova-1.0.9.zip** da origem NOVA. O catálogo foi ajustado para listar somente a skin instalada, sem a entrada do próprio repositório.
5. No Android, se o Kodi mantiver a lista antiga, limpe apenas os caches temporários do Kodi (não apague a pasta addons nem os dados da biblioteca) e reinicie o aplicativo.

## Home

O cabeçalho tem NOVA, Home, Filmes, Séries, Categorias, busca e a foto do perfil ativo do Kodi. A área de destaque usa a arte, o logo, o título, a data de estreia, o gênero, a sinopse e a avaliação do item em foco. As fileiras mostram o conteúdo que já existe na biblioteca Kodi.

## Janelas e navegação Kodi

A skin usa as janelas padrão do Kodi para Home, vídeos, música, configurações, tela de reprodução e OSD. As janelas personalizadas de categorias e aparência seguem o padrão `custom11100.xml` e `custom11101.xml`, com IDs próprios na faixa 11100–11199 reservada para janelas adicionais nas versões atuais do Kodi.

## TMDb

A skin lê os metadados e artes já importados para a biblioteca Kodi. Ela não faz scraping próprio, não chama diretamente a API do TMDb e não precisa de chave de API privada.

Para preencher as informações, configure o scraper ao adicionar suas fontes:
- **Filmes:** The Movie Database Python.
- **Séries:** TMDb TV Shows.

Na configuração do scraper de filmes, escolha TMDb como fonte de avaliação padrão para que a nota exibida na Home e a ordenação do Top 10 sejam a avaliação TMDb. Depois execute uma atualização da biblioteca. A disponibilidade dos scrapers depende da versão do Kodi e do repositório instalado.

**Sobre o Top 10:** a fileira usa os dez títulos mais bem avaliados dentro da biblioteca local. Não é uma lista mundial ou de popularidade em tempo real.

## Categorias personalizadas

Abra **Categorias → Criar/editar categorias**. A skin oferece seis espaços. Em cada espaço:
1. Escolha **Nome** e digite o rótulo que aparecerá na Home.
2. Escolha **Conteúdo** e selecione uma pasta/caminho acessível pelo Kodi.
3. Volte à Home. O atalho aparece automaticamente na fileira de categorias.

O nome e o caminho ficam guardados nos ajustes da skin do Kodi. O botão **Limpar** remove a configuração daquele espaço.

## Fontes e cores

Em **Configurações do Kodi → Interface → Skin**:
- Fontes: NOVA Roboto, NOVA Arial ou NOVA Grande. Todos os conjuntos incluem a fonte obrigatória `font13` exigida pelo Kodi.
- Cores: Vermelho, Azul, Roxo, Verde ou Dourado.

A Roboto Thin é incluída com a licença Apache 2.0 em `fonts/roboto_license.txt`. Arial usa o recurso de fonte já fornecido pelo Kodi.

## Atualizações e validação

Cada atualização enviada para `skin.nova.netflix/` aciona o GitHub Actions. O processo gera os arquivos gráficos, cria o ZIP da skin no datadir do repositório, atualiza `addons.xml` e seu MD5, valida a estrutura das janelas, as fontes, os ZIPs/XML e publica GitHub Pages. O ZIP direto da skin não é exposto na raiz.

O pipeline usa o verificador oficial de add-ons do Kodi nas linhas Leia, Matrix, Nexus, Omega, Piers e Q. Esses testes validam manifesto e pacote, mas não substituem a execução visual no aparelho.

## Licenças

Código NOVA: GPL-2.0-or-later. Fonte Roboto Thin: Apache License 2.0.
