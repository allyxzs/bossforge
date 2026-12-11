# ⚔️ BossForge — Editor de inimigos e chefes para jogos

![CI](https://github.com/allyxzs/bossforge/actions/workflows/ci.yml/badge.svg) ![HTML](https://img.shields.io/badge/HTML-5-orange) ![CSS](https://img.shields.io/badge/CSS-3-blue) ![JS](https://img.shields.io/badge/JS-puro-yellow) ![zero dependências](https://img.shields.io/badge/dependências-zero-brightgreen) ![pt-BR](https://img.shields.io/badge/idioma-pt--BR-green) ![arquivo único](https://img.shields.io/badge/arquivo_único-index.html-blueviolet) ![versão](https://img.shields.io/badge/versão-1.0.0-blue) ![MIT](https://img.shields.io/badge/licença-MIT-green)

Crie os inimigos e chefes do seu jogo direto no navegador — atributos, ataques, fraquezas, loot e fases de chefe — e teste tudo na hora numa batalha por turnos contra a Lia. Sem instalar nada, sem servidor.

![Demonstração](assets/demo.gif)

## ✨ O que ele faz

- **Bestiário** — crie, edite, duplique ou exclua inimigos, com nome, descrição, tipo, elemento, comportamento, nível e atributos (HP, ATQ, DEF, VEL, XP e ouro ao derrotar).
- **8 tipos de inimigo** — slime, esqueleto, morcego, golem, dragão, fantasma, aranha e serpente, cada um com ícone pixel art 16×16 desenhado por código e cor própria.
- **6 elementos** — fogo, gelo, raio, veneno, físico e sagrado; cada inimigo tem uma fraqueza (dano ×1,5) e uma resistência (dano ×0,5).
- **6 comportamentos** — agressivo, defensivo, errático, perseguidor, patrulha e covarde; o comportamento muda como o inimigo luta na batalha.
- **Ataques** — cada inimigo tem de 1 a vários ataques, com nome, dano base e elemento; adicione ou remova ataques no editor.
- **Loot** — itens que o inimigo derruba, com chance em % (a vitória mostra o que pode cair).
- **Chefes com fases** — marque um inimigo como chefe e crie fases: quando o HP cai abaixo do % da fase, o chefe muda de postura, com novos multiplicadores de ATQ e DEF e uma mensagem no registro.
- **Simulador de batalha** — a heroína Lia enfrenta o inimigo escolhido, por turnos: Espada (físico), Chama (fogo) ou Gelo (gelo), Defender (metade do dano) e Poção (+40 HP, 3 por batalha); o inimigo revida conforme o comportamento dele; a vitória paga o XP e o ouro do inimigo.
- **Lista com filtros** — filtre por tipo e elemento, busque por nome; estatísticas do bestiário (total de inimigos e chefes, HP médio, XP total).
- **Inimigo aleatório** — gera um inimigo completo com nome, atributos e ataques sorteados (🎲).
- **Vários conjuntos** — salve quantos bestiários quiser com nome; biblioteca com nome e autosave no navegador.
- **Exportar / importar** — JSON no formato próprio do BossForge (`{app, version, name, enemies}`) com validação: JSON inválido ou de outro app é rejeitado sem alterar nada.
- **Bestiário de exemplo** — "Bestiário de Aurel": 6 inimigos genéricos (Slime Verde, Esqueleto Errante, Morcego Sombrio, Golem de Pedra, Aranha Venenosa e o chefe Dragão de Aurel, com 2 fases), só para mostrar como tudo funciona. É um exemplo genérico, não faz parte da história canônica do Lia Adventure.

## 🚀 Como usar

1. Abra o site (ou o `index.html` direto no navegador — não precisa de servidor)
2. O bestiário de exemplo já abre pronto — clique num inimigo para editar atributos, ataques e loot, ou crie um novo
3. Clique em **⚔️ Batalha**, escolha o Slime Verde, use a Chama (fraqueza dele) e veja o "Super efetivo!"
4. Enfrente o Dragão de Aurel e veja as fases dele dispararem quando o HP cai
5. Salve o conjunto na biblioteca e exporte em JSON quando quiser guardar

![Editor com o bestiário de exemplo](assets/print-editor.png)
![Batalha contra o Slime Verde](assets/print-batalha.png)

## ⌨️ Atalhos

| Ação | O que faz |
|---|---|
| Clique num inimigo da lista | Selecionar para editar |
| 💾 Salvar inimigo | Salva as mudanças no bestiário |
| 🎲 Aleatório | Cria um inimigo com tudo sorteado |
| ⧉ Duplicar | Copia o inimigo selecionado |
| 🗡️ Espada / 🔥 Chama / ❄️ Gelo (Batalha) | Atacar com o elemento escolhido |
| 🛡️ Defender (Batalha) | Recebe metade do dano no próximo golpe |
| 🧪 Poção (Batalha) | Recupera 40 HP (3 por batalha) |

## 🛠️ Como funciona

- **Arquivo único** (`index.html`), HTML + CSS + JS puro, **zero dependências**
- Cada inimigo é um objeto: `id`, `name`, `desc`, `type` (slime/esqueleto/morcego/golem/dragao/fantasma/aranha/serpente), `element`, `behavior`, `level`, `hp`, `atk`, `def`, `vel`, `xp`, `gold`, `weakness`, `resistance`, `attacks` (lista de `{name, dmg, type}`), `loot` (lista de `{item, chance}`), `boss` (sim/não) e `phases` (lista de `{hpPct, name, atkMul, defMul, note}`)
- O dano da Lia é `max(1, ATQ − DEF do inimigo) × efetividade` (×1,5 na fraqueza, ×0,5 na resistência); o dano do inimigo é `max(1, dano do ataque + ATQ×0,5 − DEF da Lia)` com uma pequena variação
- As fases do chefe disparam quando o HP cai abaixo do % configurado, na ordem do maior para o menor %; cada fase multiplica o ATQ e a DEF do chefe
- Os ícones são mapas 16×16 desenhados por código num canvas, com a cor de cada tipo; a Lia usa o mesmo mapa 16×16 do PaletteForge/PixelForge
- Bestiários, biblioteca e autosave vivem em `localStorage` (`bossforge_sets_v1`, `bossforge_current_v1` e `bossforge_library_v1`)
- Nada é enviado para servidor nenhum — tudo acontece no seu navegador

## ✅ Verificação

Testado com Playwright + headless Chromium, **42/42 verificações, zero erros de JS**:

- bestiário de exemplo abre com 6 inimigos e 1 chefe (HP médio 98, XP total 667);
- mascote Lia desenhado (166 pixels opacos); os 8 ícones desenham e são todos diferentes;
- filtro por tipo e por elemento, busca por nome;
- criar inimigo (7 no bestiário), editar nome, trocar o tipo altera o desenho, adicionar ataque, chefe mostra a caixa de fases, adicionar fase, duplicar (8), aleatório (9), excluir (8);
- export JSON válido (download real, 8 inimigos); JSON de outro app e texto que não é JSON rejeitados sem alterar nada; import de JSON válido cria o conjunto;
- biblioteca salva e sobrevive a reload; autosave sobrevive a reload; novo conjunto vazio; carregar da biblioteca; exemplo restaurado com 6 inimigos;
- batalha: Slime Verde com 30 HP, ataque de Chama causa 24 de dano ("Super efetivo!"), defesa mantém a batalha ativa e reduz o dano, poção gasta 1 (3→2), vitória paga +12 XP e +5 de ouro; Dragão de Aurel com ATQ 99 da Lia: Gelo causa 134 de dano e dispara a FASE 1 "Asas em fúria" (ATQ 22→29) com 166/300 HP;
- layout sem overflow horizontal em 390 px de largura, no editor e na batalha.

Prints e GIF acima são capturas reais do app rodando.

## ⚠️ Limites honestos

- O JSON é o **formato próprio do BossForge** — não é o formato de uma engine específica (Godot, Unity, RPG Maker); para usar numa engine é preciso converter.
- Os dados vivem **só nesse navegador** (localStorage) — trocar de navegador ou limpar os dados apaga tudo. Use o JSON para guardar.
- A batalha é uma **simulação simples por turnos**: a Lia sempre ataca primeiro, o inimigo tem 1 ação por turno, não há itens além da poção, nem fuga, nem batalha em grupo.
- Os ícones são **desenhos simples em código**, não sprites originais — servem para visualizar o inimigo, não para usar direto no jogo.
- O bestiário de exemplo é genérico e não faz parte da história canônica do Lia Adventure.

## 💜 Feito com

BossForge é parte da família Forge — feito para o fluxo de pixel art e música do Lia Adventure, junto com o [BeatForge](https://allyxzs.github.io/beatforge/) (beat maker), o [PixelForge](https://allyxzs.github.io/pixelforge/) (editor de pixel art), o [PaletteForge](https://allyxzs.github.io/paletteforge/) (extrator de paletas), o [TileForge](https://allyxzs.github.io/tileforge/) (mapas em tiles), o [MapForge](https://allyxzs.github.io/mapforge/) (mapa-múndi), o [SfxForge](https://allyxzs.github.io/sfxforge/) (efeitos sonoros), o [StoryForge](https://allyxzs.github.io/storyforge/) (diálogos e histórias), o [AnimForge](https://allyxzs.github.io/animforge/) (animações de sprites), o [QuestForge](https://allyxzs.github.io/questforge/) (quests) e o [ItemForge](https://allyxzs.github.io/itemforge/) (itens).

Feito com ♥ e JavaScript puro — seus chefes nunca saem do seu navegador.
