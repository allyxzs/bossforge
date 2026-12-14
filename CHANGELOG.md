# Changelog — BossForge

Todas as mudanças notáveis deste projeto são registradas aqui, em pt-BR.
O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

> Registro retrospectivo da versão atual a partir do `README.md`: o README não
> informa a data de lançamento da 1.0.0, por isso nenhuma data é inventada aqui.

## [Não publicado]

### Acessibilidade

- Foco visível ao navegar por teclado (`:focus-visible` com contorno de 3px),
  para deixar claro qual controle está selecionado sem usar o mouse.

## [1.0.0]

### Adicionado

- Bestiário para criar, editar, duplicar e excluir inimigos, com nome,
  descrição, tipo, elemento, comportamento, nível e atributos (HP, ATQ, DEF,
  VEL, XP e ouro ao derrotar).
- 8 tipos de inimigo, 6 elementos (fraqueza com dano ×1,5 e resistência com
  dano ×0,5) e 6 comportamentos que mudam como o inimigo luta.
- Ataques por inimigo (nome, dano base e elemento) e loot com chance em %.
- Chefes com fases: abaixo do % de HP da fase, mudam multiplicadores de ATQ
  e DEF, com mensagem no registro.
- Simulador de batalha por turnos contra a Lia (Espada, Chama, Gelo,
  Defender e Poção), pagando XP e ouro na vitória.
- Lista com filtros por tipo e elemento, busca por nome e estatísticas do
  bestiário; inimigo aleatório completo (🎲).
- Vários conjuntos salvos com nome, biblioteca e autosave no navegador.
- Exportar/importar JSON próprio (`{app, version, name, enemies}`) com
  validação: JSON inválido ou de outro app é rejeitado sem alterar nada.
- Bestiário de exemplo genérico "Bestiário de Aurel", com 6 inimigos.
- Arquivo único (`index.html`), zero dependências, sem servidor.

### Verificação registrada no README

- Playwright + headless Chromium: 42/42 verificações, zero erros de JS.
