## 3. O que faz uma tela ser do The Sims 3

Estudo de 506 telas originais do jogo. Use esta seção para inventar: ela separa o que nunca muda do que é seu para criar.

### As famílias

Escolha pela **tarefa do jogador**, depois veja as referências com `python ferramentas/ts3.py tela NOME`.

| Família | Use quando o jogador vai… | Veja no jogo |
|---|---|---|
| **Pergunta curta** | responder uma coisa e voltar | `AcceptCancelDialog`, `TwoButtonDialog`, `ThreeButtonDialog`, `StringInputDialog`, `SetHoursDialog` |
| **Escolher de uma lista** | achar um item entre muitos | `ObjectListPicker`, `UiObjectPicker`, `SimplePurchaseDialog`, `HUDRewardTraitsShopDialog` |
| **Dois ou três painéis dobráveis** | passar algo de um lado para o outro, ou seguir passos | `Shop`, `DualPaneSimPicker`, `MovingDialog`, `TripPlanner`, `PartyPicker`, `Enrollment` |
| **Painel lateral de trabalho** | mexer em algo e ver o resultado ao vivo | `CASClothing`, `CASPhysical`, `CASMirror`, `EditTownInfoPanel` |
| **Gaveta na base da tela** | consultar sem parar o jogo | `HUDInventoryPanel`, `HUDSkillsPanel`, `EditTownLibraryPanel`, `PlayFlowBinPanel` |
| **Controle preso ao canto** | usar o tempo todo | `HUDPuck`, `Buy`, `Build`, `PlayFlowPuck`, `ZoomPuck` |
| **Diagrama** | entender relações ou montar uma combinação | `AdjustTraitDialog` (roda), `CASGenetics` (pais e filho), `HUDSimologyFamilyTreeDialog` (árvore) |
| **Registro e coleção** | ver progresso e lembranças | `HUDSkillsJournalDialog`, `HUDCollectionJournalDialog`, `HUDCelebrityJournalDialog` |
| **Objeto de verdade** | sentir que segura algo da história | `HUDScrapbook` (álbum), `HUDAdventureJournalDialog` (livro antigo), `PassportDialog` (passaporte), `ReportCard` (boletim), `CAF` (quadro na parede) |
| **Aparelho** | usar um serviço do mundo dos Sims | `SmartPhoneApp_Template`, `BlogAppDialog`, `RealEstateDialog`, `CheckWeatherDialog`, `BrowseDatingProfilesDialog` |
| **Tecnologia e outro mundo** | entrar num tema com regra própria | `TimeAlmanac` (metal cinza), `CABLoadRobot`, `CABRequiredItemsDialog` (roxo e colmeia) |
| **Surpresa** | comemorar | `CarePackageOpenedPopup`, `MysteryGiftOpenedPopup`, `AgeUpDialog` |
| **Balão** | receber uma explicação ligada a um ponto | `TutorialBubbleDialog`, `PlayFlowInstructions`, `BuyItemTooltip` |

O desenho mostra o que está no layout. Listas e textos que o jogo preenche na hora aparecem vazios; `tela NOME tudo` mostra também o que começa escondido.

### Caminhos: como o jogo monta uma tela

Este é o passo que separa "azul parecido" de "é do jogo". Desenhar de memória dá cartão branco flutuando, aba solta e lista de site pintada de azul, mesmo com as cores certas.

1. **Ache a tela original** que faz o trabalho mais parecido, na tabela acima. Substituir ou ampliar uma tela que já existe? É ela, sempre.
2. **Abra a tela:** `python ferramentas/ts3.py caminho NOME`. Sai a imagem numerada e a lista das peças, de baixo para cima, com id, posição e tamanho.
3. **Escreva o destino de cada peça** em `PROJETO.md`, seção Caminho: `tela: NOME` e uma linha por id, com `usada`, `adaptada` (o que mudou) ou `retirada` (por quê). O validador cobra uma por uma.
4. **Monte a versão fiel primeiro**, com as peças originais nos lugares originais (`montador.py`). Ponha ao lado da original. Só depois mude, uma coisa por vez, olhando as duas.
5. **Cada alternativa tem o seu próprio caminho.** Escolha outra tela original para cada letra e repita os passos 1 a 4 com ela. No `PROJETO.md`, a linha `tela:` da seção Caminho é a da A; as outras vão na linha de cada letra em Alternativas, e a lista de peças da escolhida entra depois da escolha. O que passa de uma para outra é a qualidade das peças, nunca a planta.

**A ordem das camadas numa janela de abas é esta.** Em outra família, tire a ordem do `caminho` dela. Pular uma é o que faz a tela parecer chapada:

| Camada | O que é | Medidas em `Shop` e `HUDAdventureRewardsShopDialog` |
|---|---|---|
| 1. Corpo | moldura escura, placa azul com clarão e sombra, numa imagem só | 432x643 e 508x627; o segundo corpo fica 15 mais baixo e entra por baixo do primeiro, com a dobradiça |
| 2. Clarão do título | faixa clara atrás do nome (`54c62bb0`) | 52 de altura |
| 3. Retrato | quadro fundo com a foto do assunto (`5f5a0e99`) | 54x54, no canto de cima à esquerda; o título começa 9 depois |
| 4. Abas desligadas | mais escuras, desenhadas **antes** da folha (`d88f30e4`) | 121x43, uma a cada 122 |
| 5. Folha | placa clara **em relevo**, com quina iluminada (`1d22a854`) | margem de 20 nos lados; cobre os 12 de baixo das abas |
| 6. Aba ligada | desenhada **depois** da folha, some dentro dela sem linha (`60920c1f`) | mesmo lugar e tamanho das outras |
| 7. Área branca | onde ficam lista e grade (`766f8cac`) | 12 a 14 para dentro da folha |
| 8. Colunas | fio de 1, sem linhas horizontais (`ce94bff5`) | cabeçalho em azul, acima da área branca |
| 9. Itens | foto, nome e número **direto na área branca**, sem cartão | linha de 50 a 60; foto de 42 a 54 |
| 10. Item marcado | vira uma folha pequena em relevo, a mesma peça da camada 5 | folga de 2 a 3 em volta |
| 11. Botões largos | claros, letra azul-marinho (`efcc8e0b`) | 29 os comuns, 39 o principal; 127 e 177 de largura |
| 12. Rolagem | trilho `8af6409d`, barra `07670b7c`, setas `af9e7e2a` e `27873013` | 20 de largura |
| 13. Selo e setas | bolinha clara para número (`0189747f`); setas do jogo para quantidade | selo 24; seta 22x25 |

**Outras montagens que valem conhecer:** `CASClothing` (painel lateral com abas em pé, presas na moldura), `HUDInventoryPanel` (gaveta na base), `Buy` (controle no canto), `HUDScrapbook` (objeto de verdade), Criar um Estilo (`e0ed38c3`). Rode `caminho` em todas as que lembram o seu pedido.

**Nunca faça:** cartão com borda branca flutuando na placa; botão redondo de mais e menos em cada linha; título solto sem faixa nem retrato; espaço vazio no pé da tela; conteúdo que não encosta em nada.

### Dois trilhos, a mesma exigência

- **Integrado:** a peça aparece junto de um painel do jogo, como uma extensão. O sucesso é sumir. Curva, inclinação, cor, brilho e movimento são os do vizinho; ela passa por baixo dele, as linhas coincidem, e abre e fecha com ele.
- **Criativo:** a tela tem um mundo próprio dentro, como uma feira, uma geladeira ou um encarte. O sucesso é encantar sem estranhar. Na livre, o jogo fica nas bordas e o lugar no miolo; na imersiva, o lugar toma tudo. O jogo fica **em volta**, ligado ao lugar pela mesma moldura. Painel azul pendurado embaixo de um objeto de madeira parece de outra tela: ponha os comandos dentro do objeto (uma placa, a gaveta, a etiqueta) ou faça a janela do jogo conter tudo.

**Contexto explícito.** Cubra todos os textos: quem olha ainda diz que lugar é? Se a resposta for "uma lista bonita", a alternativa não é livre, é decorada. Para chegar lá:

1. **Fotografe o lugar do jogo** (`objetos.py foto` no prédio, em vários giros, e `objetos.py lugar`, com as texturas dele). Anote de 4 a 6 sinais: no mercado são toldo verde e branco, viga vinho, parede creme de tábuas, cornija laranja, bancada verde, caixotes.
2. **Dê a cada sinal um trabalho** na tela: a bancada segura os preços, o caixote é o item, o toldo fecha o topo da folha, o carrinho mostra a compra.
3. **Use de 3 a 5 sinais.** Menos não conta a história; mais vira cenário de teatro.
4. **Pare na borda da folha**, quando a livre usa uma janela do jogo. Moldura, faixa do título, abas, rolagem, selos e botões largos ficam como no jogo. Só uma peça pode passar da folha, e pouco (o toldo passa 14 de cada lado).

**O ponto de equilíbrio**, aprovado num teste real de mercado: corpo duplo da loja original, título e abas intactos, toldo no topo da folha, nove caixotes cheios em três prateleiras com etiqueta de preço, e um carrinho de arame com as compras dentro no segundo corpo. Muito azul em volta, muita cor no conteúdo, nada competindo com o preço. Mire ali: criativo no miolo, jogo nas bordas.

O criativo não tem desconto. Além de tudo o que vale para o integrado:

- **Foto de verdade** dos modelos do jogo (`objetos.py`), montada em cena com `coloca`, `bloco` e `retrato`: caixote cheio, prato servido, carrinho com as compras dentro.
- **Uma luz só:** todas as fotos com o mesmo `giro`, a mesma `inclina` e o mesmo `quadro`. Foto com outro ângulo denuncia colagem.
- **Tudo encosta em algo:** prateleira, chão, papel. Nada flutua, nada vaza da caixa, nada atravessa.
- **Material é apoio:** madeira, toldo e papel ocupam pouco; o fundo continua claro. Tela marrom é tela reprovada.
- **O cenário trabalha:** o caixote é o botão, a etiqueta é o preço, o carrinho é a lista. Enfeite que não faz nada, tire.

### A régua: qualidade, não planta

Três telas de um mercado foram aprovadas sem ressalva. Copie delas o **acabamento**, nunca a disposição: dois painéis lado a lado servem para passar coisas de um lado para o outro, e só para isso.

| Aprovada | Por quê |
|---|---|
| Fiel: peças da loja original, grade de produtos e tabela do carrinho | ninguém apontaria o mod |
| Livre: caixotes cheios sob um toldo, carrinho de arame com as compras dentro | o objeto faz o trabalho do botão e da lista; o azul do jogo descansa em volta |
| Imersiva: a mesma feira com moldura vinho, placa creme e botões âmbar | tudo trocou de material, sem sobrar um azul |

Toda tela, em qualquer forma, tem isto em comum com elas:

- objetos reais do jogo, grandes, com as informações sempre na mesma posição;
- o resultado da ação aparece na hora, onde o jogador já está olhando;
- o número que decide (preço, prazo, sobra) sempre à vista, perto da ação;
- uma só ação mais forte que as outras;
- nenhum texto de instrução: a tela se explica pelo desenho;
- **todo objeto é da época e do lugar**: certificado moderno emoldurado numa taverna denuncia. Sem o objeto certo, use um símbolo desenhado ou tire o quadro.

### Tela imersiva: outra pele, outra forma, as peças do jogo

O próprio jogo faz isso: o diário de celebridade é dourado, o futuro é roxo com colmeia, o livro da China é papel antigo. É a melhor escolha quando o mod **é um mundo**: gigantes, RPG, magia, piratas, outra época, um lugar com cara forte. Para um controle que o jogador usa o tempo todo, ou ao lado de um painel azul, prefira a fiel ou a integrada.

1. **Escolha a forma pelo tema**, não pela A: livro aberto, mesa vista de cima, muro, pergaminho que desce, mapa. Procure a tela original dessa família (`HUDScrapbook`, `HUDAdventureJournalDialog`, `PassportDialog`, `CAF`) e monte com as peças dela. É ela que dá proporção, curva, relevo e encaixe.
2. **Vista cada peça** com `vestir(imagem, tom)`. Ela troca as cores pela luz de cada ponto, então quina, brilho, fio e sombra do jogo ficam. `TONS` traz `moldura`, `creme`, `ambar` e `verde`; para o seu tema, escreva a rampa do escuro ao claro.
3. **Uma paleta de cinco papéis**, tirada das texturas do lugar, nunca da memória:

| Papel | No jogo | No mercado | Exemplo num RPG | Exemplo com gigantes |
|---|---|---|---|---|
| Moldura, o mais escuro | azul-aço | vinho `7a3423` | ferro escuro | pedra musgosa |
| Placa e folha, o mais claro | azul-claro | creme `faf2d8` | pergaminho | céu enevoado |
| Ação: aba, botão, rolagem | azul-vivo | âmbar `e6a03c` | ouro velho | cobre |
| Segundo material | azul médio | verde `3f8a4e` | couro vinho | verde-folha |
| Letra | azul-marinho | marrom `3a1f10` | tinta quase preta | verde bem escuro |

4. **Troque tudo ou não troque.** Uma letra azul-marinho esquecida numa etiqueta creme denuncia. Confira texto, seta, selo, ícone, dica, sombra (escura no tom do tema, `3a2410` e não preta) e cada estado do botão.
5. **O fundo continua claro.** A primeira versão deste mercado foi reprovada por ter fundo marrom em tudo: a madeira brigava com a comida. A aprovada tem mais creme que tudo, e o material pesado só na moldura e na viga.
6. **Um gesto de arquitetura** pode sair da silhueta: o toldo com a placa pendurada, a lombada do livro, a corrente do portão. Ele encosta em algo e tem sombra. O X e a ação principal continuam onde o jogador procura.
7. **Teste das duas distâncias:** de longe, a pessoa diz o tema; de perto, reconhece as abas, a folha em relevo e os botões do The Sims 3.
8. **A letra é a do jogo.** Fonte temática só em desenho de placa, com uma ou duas palavras.

### Quanto dá para fugir do azul

O jogo sai do azul quando a tela **é** uma coisa do mundo, e nunca por decoração.

| Grau | O que muda | O que continua | Exemplo do jogo |
|---|---|---|---|
| **0. Azul** | só a forma e o conteúdo | tudo | quase todas |
| **1. Tingido** | a cor da moldura e da placa inteiras | forma, volume, esfera, posições | diário de celebridade, em dourado |
| **2. Textura** | desenho leve na placa, cor da moldura | anatomia do painel, texto azul-marinho | robôs: colmeia e moldura roxa |
| **3. Objeto ou lugar** | material, contorno e abas viram parte dele | visto embaixo à direita, luz, sombra, leitura clara | álbum, passaporte, livro antigo |

- Ferramenta comum, usada toda hora: grau 0.
- Mod com tema próprio (magia, praia, máfia): grau 1 ou 2 no geral, e **uma** tela de grau 3, a mais importante.
- No grau 3, as abas do objeto são abas de verdade: marcador de papel, fita, divisória. Botão azul comum não entra; o visto continua, porque o jogador procura por ele.
- `tingir(imagem, cor)` faz o grau 1. `papel`, `madeira`, `tecido` e `metal` são a base do grau 3. Aí o texto deixa de ser azul: use a tinta escura do próprio material, com contraste de 4,5 ou mais. Dourado, vermelho e verde pedem texto escuro da mesma família, não azul.
- `Tela.dialogo(x0, y0, x1, y1, cancelar=, fechar=)` entrega a janela de diálogo pronta, com a saliência do visto e o recorte do X, e devolve onde os botões ficam.
- Uma tela tem **um** grau. Metade papel e metade painel azul parece erro.
- Pedidos como "realista", "colorido", "com cara de" e "redefinir" são grau 3. Comece pelo quadro de referências.

### Pesquise o lugar, não só a tela

O jogo já desenhou quase tudo que um mod quer representar: o mercado, a floricultura, o hospital, a banca de livros, o quarto de criança. Copie de lá os materiais, as cores e os objetos. Quem joga reconhece sem saber por quê.

Antes de desenhar, monte um **quadro de referências** com quatro partes e guarde a imagem em `PROJETO.md`:

| Parte | Pergunta | Comando |
|---|---|---|
| **Tela** | Como o jogo resolve isso hoje? | `ts3.py layouts shop`, `ts3.py tela Shop` |
| **Lugar** | Onde isso acontece na cidade? | `objetos.py achar grocery`, `objetos.py lugar grocery` |
| **Coisas** | Que objetos reais aparecem? | `objetos.py folha apple#foodWhole,lettuce#lettuce_whole` |
| **Dados** | Nomes, preços, categorias verdadeiros? | `objetos.py tabela Ingredients CanBuyFromStore=True` |

- Os nomes internos são em inglês. Tente sinônimos: grocery, market, food, shop.
- `lugar` devolve a foto do prédio e todas as texturas dele. **Tire as cores dali com conta-gotas** e anote: material, cor, onde usa. Exemplo, o mercado: toldo listrado verde `#3f8a4e` e branco, madeira creme, cornija laranja, moldura vinho, prateleira cheia ao fundo.
- Escolha **um** traço marcante do lugar (o toldo, a placa, o balcão) e no máximo dois de apoio. O lugar inteiro não cabe numa tela.
- Nunca invente produto, preço ou nome que o jogo já tem.
- Leia também o que a tela original faz bem. Uma tela que "redefine a experiência" precisa manter tudo que a antiga fazia, e melhorar o que cansava. Faça a lista das duas coisas.

### Realista e colorido, sem deixar de ser The Sims 3

"Realista" aqui quer dizer **parece feito de coisas de verdade**, na luz do jogo. Não é foto da internet, nem 3D brilhante.

1. **Objeto de verdade é a foto do modelo do jogo**, grande, com sombra de contato embaixo. Nada de pictograma no lugar do produto.
2. **Material tem textura e espessura.** Madeira tem veio e canto arredondado, tecido tem dobra e franja, papel tem fibra, metal tem reflexo curto. Desenhe com `madeira()`, `tecido()` e `papel()`, nas cores tiradas do lugar.
3. **A cor viva tem endereço.** Conteúdo e o traço marcante do lugar são coloridos; o que segura a leitura (texto, preço, botões) fica sobre fundo calmo e claro. Proporção que funciona: 60% material neutro, 25% conteúdo, 10% cor do lugar, 5% destaque.
4. **Um destaque só**, com a cor mais quente da tela, na ação principal.
5. **Tudo na mesma luz**, de cima e da esquerda, com a mesma sombra curta. Coisa realista com luz diferente parece colagem.
6. **Encha como o lugar é cheio.** Prateleira vazia parece defeito. Se há poucos itens, use uma prateleira menor.
7. **Coisas se apoiam.** Produto fica pousado numa tábua ou dentro de uma cesta (`pousar()`), nunca flutuando num cartão.

### Onde a tela aparece

| Momento | Categoria ao carregar | Referência de posição, em 1024x768 |
|---|---|---|
| Criar um Estilo e CAS | `UICategory.CAS` | painel à esquerda; veja `CASClothing` |
| Modo Viver, ao lado do jogo | `UICategory.HUD` | a barra ocupa 0 a 640 de largura e os 165 de baixo (`HUDSimDisplay`); as gavetas, de 618 para a direita (`HUDInventoryPanel`) |
| Compra e construção | `UICategory.BuildBuy` | canto de baixo à esquerda, 268x159 (`Buy`) |
| Janela que para o jogo | `UICategory.Dialogs` | centralizada; a loja original usa 929x665 (`Shop`) |

A tela inteira precisa caber em 1024x768 com 14 de folga. Painel que convive com a barra do Modo Viver tem no máximo 580 de altura. **Lista maior que a grade:** páginas quando o jogador procura por posição (até umas cinco), rolagem quando a lista é longa ou de tamanho desconhecido. Nunca as duas.

### Quando a tela substitui uma que já existe

**Troque o rosto, mantenha o motor.** O jogo já sabe comprar, vender, cobrar, guardar no inventário e avisar quando falta dinheiro. Chame essas funções em vez de refazer:

- Descubra com `ts3.py api CLASSE`. Na loja: `ShoppingModel` traz `BuyMultipleItems`, `TotalFunds`, `SaleActive`, `SaveCart` e o nome da loja; o dinheiro da família está em `Household.FamilyFunds`.
- Se o motor recusar ou der erro, abra a tela original. O jogador nunca pode ficar sem comprar por causa do seu mod.

**Compra, o que o jogador espera:** ver o produto, o preço e quantos já tem; somar com um clique e tirar com outro; ver o total e o que sobra de dinheiro mudando na hora; esvaziar com volta; e o botão de pagar dizendo o valor. Sem dinheiro, o botão desliga e o total muda de cor **e** mostra o quanto falta. Sair com o carrinho cheio pergunta uma vez.

### Cor fora do azul: como declarar

Em `PROJETO.md`, uma linha com nomes de telas do jogo ou `lugar:MODELO`, separados por espaço. Texto livre não serve:

```
referência de cor: HUDAdventureJournalDialog lugar:fishingChest
```
