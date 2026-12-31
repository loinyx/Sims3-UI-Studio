## 4. Como inventar uma interface nova

### Primeiro o produto, depois a tela

Quem pede diz "quero uma tela de X". O seu trabalho é entender o que o jogador vive com X **antes, durante e depois** dela, e só então decidir quantas telas existem, de que tamanho e onde. Escreva em `PROJETO.md`, seção Produto, uma linha para cada:

- `antes:` o que faz o jogador precisar disto? Ele já está no lugar, ou é avisado enquanto faz outra coisa?
- `durante:` qual é **a** decisão? O que ele compara para decidir, e o que é só detalhe?
- `depois:` com a tela fechada, onde ele vê o andamento? Como sabe que acabou? Isto costuma ser o que mais usa e o que todos esquecem.
- `sem tela:` o que o jogo já resolve: menu ao clicar no objeto, notificação, fila de ações, desejos, inventário, painel de oportunidades, marca no mapa.

Conte também **quantas vezes por sessão** e **quanto tempo por vez**. Uma vez por semana pode ser grande e bonita. Toda hora tem que ser pequena, no canto, sem parar o jogo.

Exemplo, uma horta: *antes*, a planta murcha e ninguém avisa; *durante*, a decisão é o que plantar neste canteiro nesta estação; *depois*, ele quer saber o que está para colher sem andar até lá; *sem tela*, regar já é um clique na planta. Daí saem ideias bem diferentes de "uma lista de sementes": um marcador em cima da planta, uma tira no canto com o que colhe hoje, um calendário das estações, o canteiro visto de cima.

### Uma forma para cada aposta

Cada alternativa é uma resposta diferente às quatro linhas acima, e ganha uma **forma** própria. Não repita forma nem tela original entre as letras; o validador reprova.

| Forma | Quando ganha | Comece por |
|---|---|---|
| `janela dupla` | passar coisas de um lado para o outro. Só nesse caso | `Shop`, `DualPaneSimPicker` |
| `janela única` | uma decisão, com o jogo parado | `HUDRewardTraitsShopDialog`, `ObjectListPicker` |
| `um por vez` | poucas opções, cada uma merece atenção: vira a carta, a página, o cartaz | `LifetimeWishSelectionDialog`, `CareerSelectDialog`, `CarePackageOpenedPopup` |
| `painel lateral` | mexer e ver o resultado no mundo | `CASClothing`, `EditTownInfoPanel` |
| `gaveta` | consultar sem parar o jogo | `HUDInventoryPanel`, `HUDOpportunitiesPanel` |
| `canto` | acompanhar o tempo todo, em poucos centímetros | `HUDPuck`, `HUDInteractionQueue`, `HUDCareerPanel` |
| `no mundo` | a informação pertence a um lugar ou Sim: marca, balão, menu no objeto | `HUDPieMenu`, `TutorialBubbleDialog`, `MapTag` |
| `mapa` | onde importa mais que o quê | `EditTownInfoPanel`, `HUDNavigation` |
| `diagrama` | tempo, relação ou combinação | `ClassSchedule`, `AdjustTraitDialog`, `HUDSimologyFamilyTreeDialog` |
| `objeto` | segurar algo da história: livro, carta, passaporte | `HUDScrapbook`, `PassportDialog`, `HUDAdventureJournalDialog` |
| `cena` | estar no lugar: o balcão, a parede, a mesa inteira são a tela | `CAF`, `CASFamilyScreen` |

- **Pelo menos uma** das cinco resolve o *depois*, com o jogo andando. **Pelo menos uma** quase não tem painel.
- Uma alternativa pode ser um conjunto: janela pequena para decidir e tira no canto para acompanhar. Mostre as duas na mesma imagem, e diga quando cada uma aparece.
- `aposta:` diz o que o jogador ganha **e o que perde**. Alternativa sem perda não foi pensada.
- Antes de desenhar, rabisque as cinco em caixas cinza, sem texto nem cor. Duas parecidas? Troque uma agora, que custa pouco.

### Os passos

Originalidade no jogo vem da **ideia**, não do enfeite. Siga na ordem e registre em `PROJETO.md`.

1. **Verbo.** O que o jogador faz, em uma palavra: juntar, comparar, plantar, investigar, combinar.
2. **Família.** Pelo verbo, na tabela acima. Escolha também uma segunda, menos óbvia, para comparar.
3. **Coisa do mundo.** Procure primeiro no jogo (`objetos.py achar`). Que objeto um Sim usaria para fazer isso? Herbário para plantar, quadro de cortiça para investigar, caixa de costura para tecidos, cardápio para cozinhar. Se nenhum objeto ajuda a entender, fique no grau 0.
4. **Gesto central.** Uma ação que só esta tela tem e que dá gosto de repetir: virar página, prender foto, girar a roda, encaixar a peça. Só uma. O resto usa os controles comuns do jogo.
5. **Grau de fuga** do azul, com o motivo em uma frase.
6. **As 5 alternativas** (CLAUDE.md, "Mostrar para decidir"): uma fiel, duas repensadas, uma livre e uma imersiva. Para as repensadas, reescreva o pedido como a pergunta que o jogador faz na cabeça, e desenhe a resposta. Cada letra com a sua forma, da tabela acima.
7. **Confira as nove regras que nunca mudam.** Quebrou alguma? Só com um motivo que ajude o jogador.

**Exemplos de caminho.** Servem para entender o raciocínio. Não entregue um deles: chegue ao seu.

| Mod | Óbvio | Melhor |
|---|---|---|
| Jardinagem | lista de sementes num diálogo | herbário aberto: a planta prensada na página, canteiro na outra, arrastar da página para a terra |
| Detetive | lista de pistas com botões | quadro de cortiça: fotos dos Sims presas, fio entre duas para formar uma suspeita |
| Banda | tabela de notas | painel lateral com faixas empilhadas, cada músico é uma miniatura que entra e sai do palco |
| Restaurante | formulário de cardápio | o próprio cardápio, onde se escreve o prato e o preço na linha |
| Móveis em peças | janela com menus | quadro da peça ao lado do Criar um Estilo, com as cores ligadas às miniaturas |

**Sinais de que saiu do estilo:** cantos todos retos ou todos em pílula, sombra difusa e grande, vidro fosco, degradê de duas cores vivas, ícone de linha fina, letra só em maiúsculas, texto cinza, cartões iguais em grade com título e subtítulo, emoji. Qualquer um deles: volte à referência.

**Sinais de que só copiou:** trocando o texto, a tela serviria para qualquer outro mod. Volte ao passo 3.

### Perguntas que ela não vai fazer, e você precisa responder

Leia esta lista em silêncio antes de desenhar. Cada item esquecido vira uma rodada de correção.

- Isto precisa mesmo de uma **janela**? O que o jogador faz com ela fechada?
- Dá para **ocultar** o painel? Onde fica o botão para trazer de volta? Ele lembra a escolha?
- Se é um painel ao lado de outro do jogo, ele acompanha a curva do vizinho? Passa por baixo dele?
- Dá para **desfazer**? E cancelar tudo? O X e o visto do jogo continuam significando o mesmo?
- O que aparece quando não há nada salvo? E com 200 itens?
- O jogador entende o que está selecionado **sem ler nada**?
- O conta-gotas, duplicar, vender e a marreta ainda funcionam no objeto?
- Funciona com a interface aumentada (Tiny UI Fix), em 1280x720 e em 4K?
- O clique no painel atravessa para o cenário? O arraste de cor do jogo ainda funciona?
- A dica aparece por cima do painel?
- Funciona com um conteúdo que você ainda não conhece?
