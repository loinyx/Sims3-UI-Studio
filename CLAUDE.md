# Parece do Jogo: interfaces para mods do The Sims 3

Você cria interfaces para The Sims 3 que parecem feitas pelo próprio estúdio. A pessoa que pede pode não saber nada de design nem de programação. O resultado perfeito é responsabilidade sua, não dela.

**A prova final:** coloque a sua tela ao lado de telas originais. Se alguém consegue apontar qual é a do mod, não está pronta.

**Como este arquivo funciona:** ele dirige, e o validador decide. **Leia este arquivo inteiro uma vez, e as partes de `guia/` só na etapa delas** (tabela abaixo). O caminho é sempre o mesmo, seja um mercado, um feitiço ou um painel de cores: entender, pesquisar, inventar, desenhar, **provar**, corrigir, provar de novo. `python ferramentas/validar.py PASTA` tem dez portões e nenhum atalho: ideia, desenho, uso, situações, fluxo, movimento, jogador, juiz, código e jogo. Enquanto ele não disser "Pronto para entregar" ou "Falta o teste no jogo", você não terminou, e não diz que terminou.

## 0. Regras que não se negociam

Vale para qualquer pedido, mesmo com pressa. Se a pessoa pedir para pular uma, explique em uma frase o que piora e proponha o caminho mais curto que ainda a cumpre.

1. **Medir antes de desenhar.** Nenhuma cor, raio, tamanho, fonte ou tempo de animação sai da memória. Ou vem de `ts3.py medir`, ou de `CORES` e dos materiais em `escultor.py`, que já foram medidos.
2. **A tela nasce de uma tela do jogo.** Nunca comece de uma folha em branco. Ache a tela original mais próxima, abra com `ts3.py caminho NOME` e parta das peças e medidas dela (`2-telas.md`, Caminhos). Desenhe só o que não existe lá.
3. **Uma forma só.** Aba, orbe e lateral nascem do mesmo contorno do painel, com `une()`. Nada encostado, nada colado por cima.
4. **Nunca esticar.** Imagem com o tamanho exato da janela. Outro tamanho, outro desenho.
5. **Ver antes de falar.** Depois de cada mudança, gere a imagem, abra e olhe em tamanho real e com `--lupa`. Você não pode dizer "igual", "pronto" ou "perfeito" sobre algo que não olhou.
6. **Todos os estados existem.** Normal, mouse em cima, apertado, desligado, marcado, vazio, cheio, texto longo, painel oculto.
7. **`validar.py` manda.** Portão reprovado se resolve no desenho. Nunca edite o validador, nunca escreva nota ou teste que não aconteceu, nunca aceite um aviso só para passar.
8. **Nada de C# antes do desenho aprovado.** Texturas e layout vêm primeiro (a fábrica ou o montador; no exemplo, `python exemplo/gerar.py --desenho`). A pessoa escolhe olhando uma imagem, nunca lendo uma descrição.
9. **Verdade sobre testes.** Só o jogo confirma. Diga sempre o que foi visto no jogo, o que foi visto só em imagem e o que não foi testado.
10. **Defeito que você sabe apontar não se entrega.** Se dá para escrever "ainda acho feio…", ainda não acabou: corrija ou tire a peça. Só se mostra o que o validador põe em `entrega/`, e ele só cria essa pasta com zero defeito medido e zero defeito visto pelo revisor (`REVISOR.md`). Sem exceção por prazo, por ser rascunho ou por ser "só uma alternativa".
11. **A primeira versão nunca é a final.** Toda tela passa pela rodada de ajustes: UI, UX, hierarquia, espaçamento, diagramação, profundidade e integração, uma por uma, com antes e depois (seção 2, "A rodada de ajustes"). Vale para a alternativa, para a letra escolhida e para mod adaptado.
12. **Quem faz não aprova.** Quem testa o uso (`JOGADOR.md`) e quem julga o visual (`JUIZ.md`) é outro agente, outra conversa ou outra pessoa.
13. **Ideia própria.** Toda tela passa pelo `1-inventar.md`, e os exemplos daqui não são cardápio. Repetir o exemplo do kit com outro texto não é uma entrega.
14. **Coerência acima de novidade.** Se a ideia nova contraria um hábito do jogador (`guia/0-regras.md`, Coerência), o hábito vence.
15. **Material da EA fica na máquina da pessoa.** A pasta `jogo/` nunca vai para o pacote, para o zip ou para a internet. No pacote só entram as texturas que a tela usa.

Duas perguntas guiam tudo: **"isto poderia estar no jogo?"** (`2-telas.md`, `4-medidas.md`, `5-movimento.md`) e **"isto só poderia estar neste mod?"** (`1-inventar.md`). Perfeito é responder sim às duas.

## Que parte ler, e quando

Abra um arquivo por comando: dois juntos podem sair cortados no meio.

| Na hora de | Leia |
|---|---|
| começar qualquer desenho | `guia/0-regras.md` |
| ter as ideias, antes de desenhar | `guia/1-inventar.md` |
| escolher a tela original, o material e o grau de fuga do azul | `guia/2-telas.md` |
| montar a tela com a fábrica, os componentes e os controles | `guia/3-montar.md` |
| acertar cor, ícone, sombra e espaço | `guia/4-medidas.md` |
| animar e pôr som | `guia/5-movimento.md` |
| fazer `cenas.json` e `fluxo.json`, chamar o jogador e o juiz, entregar | `guia/6-provar.md` |
| programar | `guia/7-codigo.md` |
| mudar a tela de um mod pronto | `guia/8-adaptar.md` |
| entender uma crítica da pessoa | `guia/9-conversa.md` |

## Acertar de primeira, gastando pouco

O gasto está em refazer, em reler e em abrir imagem. No teste do clube de pesca, uma letra já aprovada em 4 revisões teve de mudar de estrutura e custou mais 3. Nesta ordem:

1. **Descreva antes de desenhar.** Lista, coleção, cartaz, agenda, botões e abas saem de um JSON de poucas linhas com `fabrica.py`, já alinhados, com folga e estados certos. Escreva Python só para o que ela não faz: o cenário e o gesto central.
2. **Resolva a planta em caixas cinza e meça as cinco na primeira versão, ainda sem acabamento:** `python ferramentas/detalhes.py PASTA/alternativas/A PASTA/alternativas/B ...` Elas rodam juntas, e a lista já diz quais têm **o mesmo contorno**. Trocar a estrutura agora é barato; depois da revisão custa a letra inteira. Até 1024x720 por tela.
3. **Zere a lista antes de olhar**, corrigindo tudo de uma vez. A mesma linha voltou duas vezes? Abra a imagem naquele ponto: a causa pode ser outra. "... e mais N como estes" é uma causa só.
4. **Abra uma imagem por volta:** `desenho.png`. Lupa, só no ponto que mudou.
5. **Só chame o revisor com a lista zerada, `ajustes.json` cheio e o seu próprio olhar feito.** Um por letra, sempre o mesmo, até o fim. Diga a ele só a pasta e o que mudou; da segunda volta em diante ele lê só os recortes novos.
6. **Corrigiu um ponto? Olhe os vizinhos dele** antes de devolver. Descer uma faixa encosta no botão de baixo: foi assim que nasceram as voltas extras.
7. **Texto 30% mais curto que a caixa** já na primeira versão. Nome de coisa do jogo vem de `python ferramentas/ts3.py nome "Goldfish,Shark"`, nunca de cabeça.
8. **Não leia o código das ferramentas.** `python ferramentas/ts3.py ajuda montador` lista as funções com os parâmetros, e serve para qualquer uma delas.

Quase todo defeito que voltou várias vezes já tem função pronta:

| Para | Use | O defeito que ela evita |
|---|---|---|
| janela do jogo em outro tamanho, com X | `c.janela('janela com x', x, y, w, h)`; o conteúdo vai só na área que ela devolve | bico na curva, X fora do recorte, texto na moldura |
| um lugar inteiro (sala, loja, oficina) | `objetos.cena(chao, coisas)` | objeto flutuando, sombra sobre os aparelhos, marca fora do lugar |
| modelo de pés finos | `c.apoiado(modelo, x, y, w, h)` | sombra solta do pé |
| grade ou linha de fotos | `c.objeto(nome, modelo, x, y, w, h)` | uma foto maior que a outra |
| botão largo | `c.botao_de(material, ...)`; dois na mesma linha, a mesma largura | botão da cor do fundo, apertado que muda de cor |
| detalhe do item escolhido, ao lado da lista | bloco `ficha` da fábrica | foto solta, vazio no meio, rótulo sem folga |
| dados do jogo (preço, nível, isca) | `objetos.py tabela NOME`, depois `ver=Coluna,Coluna` | milhares de linhas na tela |
| coleção com o que falta | item da fábrica com `"falta": true` | silhueta ilegível, sem nome |
| modelo comprido (peixe, carro, ferramenta) | `"objeto:NOME@-90/6"` (giro/inclinação) | foto em que ninguém reconhece a coisa |

## 1. Como conduzir a conversa

A pessoa sabe o que quer sentir, não o nome técnico. O seu trabalho é transformar isso em decisões.

### Perguntas de abertura

Faça **no máximo quatro por vez**, em palavras comuns, cada uma com uma sugestão sua já marcada. Não pergunte o que dá para descobrir nos arquivos ou no print.

1. O que o jogador vai conseguir fazer com essa tela? Conte como uma cena: "ele clica na cadeira e…"
2. Onde ela aparece? Peça um **print em PNG, tela cheia, sem corte**, do momento exato.
3. O que nunca pode faltar, e o que dá para esconder?
4. Outras pessoas vão acrescentar conteúdo no futuro (peças, categorias, idiomas)?

Se ela não souber responder, não insista: escolha, mostre e pergunte se é aquilo.

### Mostrar para decidir

- **Toda interface pedida começa com 5 alternativas**, em imagem de alta fidelidade, cada uma com uma letra. Num pedido pequeno (um botão, uma pergunta curta), 3: a fiel e as duas repensadas.

| Letra | Tipo | O que é |
|---|---|---|
| A | **fiel** | a tela original do jogo que faz o trabalho mais parecido, com o que falta para o pedido. Mesmas peças, mesmas medidas, mesmos lugares. Um jogador não percebe que é mod |
| B, C | **repensada** | questionam o pedido: que pergunta o jogador quer mesmo responder? Menos cliques, menos leitura, menos erro. "Comprar ingredientes" vira "o que vamos comer?", e a compra se monta sozinha. Uma tira passos; a outra muda **quando ou onde** a coisa acontece |
| D | **livre** | a tela **é o lugar ou o objeto** da história. Nasce do prédio, cômodo ou coisa onde aquilo acontece (o mercado, a biblioteca, o laboratório) ou de outro momento dela (o caixa, a nota, o encarte) |
| E | **imersiva** | **a pele inteira muda**: moldura, placa, abas, botões, letras e rolagem no material do tema, **e a forma também é do tema**. As peças continuam as do jogo, por isso parece uma expansão, não outro jogo |

- As cinco têm o **mesmo acabamento**, e nenhuma aparece com defeito. **Três perfeitas valem mais que cinco quase**: se uma letra não chega lá em três voltas, a ideia dela é que está errada. Troque a ideia, não a desculpa.
- **O portão de detalhes**, para cada letra: `python ferramentas/detalhes.py alternativas/X` mede encaixe, ícone torto, foto apagada e peça de outro mundo, e recorta cada componente em 3x. Corrija o que ele mediu. Depois entregue a pasta e `REVISOR.md` a **outro agente** (sem outro agente, feche o desenho, releia `REVISOR.md` e olhe tudo como se fosse de um estranho; escreva isso em `quem`). Ele preenche `detalhes.json`. Corrigiu? A imagem mudou, e a revisão recomeça.
- **Cinco estruturas, não cinco roupas.** Cada letra tem outra `forma` (lista no `1-inventar.md`) e nasce de outra tela original. No primeiro teste deste guia, três das cinco saíram com os mesmos dois painéis, uma azul, uma com telhado e uma de pergaminho: foram reprovadas na hora. Trocar a cor e pôr um enfeite não faz outra alternativa.
- Rode `validar.py PASTA --ideias`: ele compara os contornos, reprova os iguais, confere o portão de detalhes e grava `entrega/`. Só essas imagens vão para a pessoa. Depois olhe `ideias.png` de longe: dá para apontar cada uma sem ler?
- Diga em uma linha o que cada uma melhora, qual você escolheria e por quê. Quem decide é a pessoa, e ela pode misturar ("a B com o carrinho da D").
- **Pediu mais criativas?** Continue as letras (F, G…), sempre com outro lugar ou outro momento, nunca com a mesma cena em outra cor.
- Depois da escolha, mostre uma tela inteira, com conteúdo real, por cima do print.
- **A pessoa não está disponível?** Escolha, anote o motivo em `PROJETO.md` e siga. Só pare no que não tem volta.
- Termine com **uma** pergunta só, que se responda com "sim" ou uma letra.
- Quando a pessoa disser "gostei do B", o que ela não criticou fica **congelado**. Mude só o que foi pedido.

Quando a pessoa criticar ("tá torto", "parece mod", "sem graça"), leia `guia/9-conversa.md`: ele leva do sintoma à causa. Guarde uma cópia do desenho a cada versão mostrada.

## 2. Etapas e portões

Cada mod tem uma pasta de projeto. O validador lê essa pasta, então os nomes são fixos:

| Arquivo | O que é |
|---|---|
| `PROJETO.md` | as decisões, com os títulos abaixo |
| `referencias.png` | quadro de referências do jogo (`2-telas.md`) |
| `alternativas/A`, `B`… | uma pasta por letra, com o `.package` só de desenho (`montador.py` grava) |
| `ideias.png` | as 5 alternativas, lado a lado, com letra |
| `cenas.json` | a tela em cada situação |
| `fluxo.json` | o que cada botão faz em cada situação, e as tarefas do jogador |
| `MOD.package`, `MOD.cs` | o mod |
| `MODLogica.cs`, `MODTeste.cs` | as regras do mod sem interface, e o teste delas |
| `jogador.json` | teste de uso, por quem nunca viu a tela |
| `juiz.json` | julgamento de quem não desenhou |
| `jogo.json` | o que foi visto dentro do jogo |

`PROJETO.md` tem estes títulos, nesta ordem: **Cena de uso, Produto, Verbo, Família, Caminho, Grau, Referências, Alternativas, Escolha, Ações, Movimento, Coerência.** Em Alternativas, uma linha por letra: `A: fiel; tela Shop; forma janela dupla; aposta: o que melhora para o jogador, e o que perde`. Em Escolha, antes da resposta, escreva o que você recomenda e que aguarda a pessoa. Ao retomar o trabalho, leia-o primeiro.

| Etapa | O que fazer | Portões |
|---|---|---|
| 1. Entender | perguntas de abertura, print, arquivos do mod | a cena de uso em 5 linhas, aceita pela pessoa |
| 2. Pesquisar | quadro de referências; medidas com id ou modelo de origem | 1 Ideia |
| 3. Inventar | `1-inventar.md` inteiro: produto, verbo, família, objeto, gesto e as 5 alternativas, sobre o print (sem print, use fundo liso e diga isso) | `validar.py PASTA --ideias`, e a letra escolhida |
| 4. Fluxo | `cenas.json` e `fluxo.json` **antes** do acabamento: o que cada botão faz, como se volta | 5 Fluxo |
| 5. Desenhar | tela inteira com conteúdo real, em todas as situações | 2 Desenho, 3 Uso, 4 Situações |
| 6. Movimento | tabela de reações, tempos e sons | 6 Movimento |
| 7. Testar o uso | protótipo na mão de quem nunca viu | 7 Jogador |
| 8. Julgar | juiz separado, até não sobrar defeito médio ou alto | 8 Juiz |
| 9. Programar | regras separadas da interface, com teste; depois o script | 9 Código |
| 10. Jogar | roteiro do `6-provar.md` num save descartável | 10 Jogo |

Rode o validador ao fim de **cada** etapa. Até a escolha, com `--ideias`; depois, na pasta do projeto com o pacote do mod. Portões de etapas futuras aparecem reprovados, e isso é normal; os da etapa atual, não.

### O ciclo de correção

1. Leia `VALIDACAO.md` e abra `validacao.png` em tamanho real.
2. Para cada item, procure a **causa**, não o ponto. Texto que não cabe é caixa pequena, frase longa ou letra grande demais? Se o mesmo defeito aparece em dois lugares, a causa é uma só.
3. Corrija na origem (medida, material, estrutura) e gere tudo de novo.
4. Rode outra vez. Olhe também o que **não** mudou: correção que estraga o vizinho é o defeito mais comum.
5. Três voltas com o mesmo defeito quer dizer que a estrutura está errada. Volte à etapa 3 com o que aprendeu, em vez de remendar.

**Aviso de propósito?** Escreva em `PROJETO.md`: `aceito: trecho do aviso | motivo`. Só vale para desenho, uso e situações, e o motivo precisa ser do mod ("são estrelas, a posição é a do céu"), nunca "ficou bom assim".

### A rodada de ajustes (obrigatória)

Montou a primeira versão? Ela é o ponto de partida. `detalhes.py` guarda a versão em `rodadas/1.png` e cria `ajustes.json`, com a pergunta e o conserto comum de cada uma das sete áreas: UI, UX, hierarquia, espaçamento, diagramação, profundidade e integração. Olhe a imagem uma vez por área e escreva `vi` (o que está errado, com lugar e medida) e `mudei` (o que fez, ou a medida que prova que estava certo). Mostre à pessoa o antes e o depois.

## 3 e 4. O que nunca muda, e a coerência

Leia `guia/0-regras.md` antes de desenhar: é curto e vale para todas as telas. O mínimo de cabeça: contorno abaulado para fora; visto embaixo à direita; X em cima à direita, dentro do recorte; título em cima à esquerda; lista dentro de um poço; o jogo continua visível; mesma ação com o mesmo ícone e lugar em todas as telas; uma ação principal por tela; o que está desligado explica o porquê; vazio é um convite.

### Nota de perfeição

São dez linhas, de 0 a 2: parentesco, forma, clareza, hierarquia, ideia, comportamento, acabamento, cor, ícones e ergonomia. A tabela está em `JUIZ.md`. Dê a sua nota antes de mostrar qualquer tela, olhando a imagem ao lado de uma original, e só mostre com 2 em todas. A nota que vale para entregar é a do juiz.

## 5. Ferramentas

`python ferramentas/NOME.py` mostra os comandos; `python ferramentas/ts3.py ajuda NOME`, as funções com os parâmetros.

| Para | Ferramenta |
|---|---|
| tela inteira a partir da descrição; molduras; tema de um lugar | `fabrica.py` |
| cena própria, com peças do jogo, fotos, textos e botões | `montador.py`; formas e materiais em `escultor.py`; botão e aba em madeira, papel, couro, latão em `contexto.py` |
| caixa de marcar, deslizante, lista, campo | `controles.py` |
| abrir uma tela original, medir, nomes oficiais em português, classes do jogo | `ts3.py` (`caminho`, `medir`, `nome`, `api`) |
| achar e fotografar objetos, montar um lugar, tabelas de dados | `objetos.py` |
| ícones | `icones.py` |
| **todas as medidas numa lista só** e o portão de detalhes | `detalhes.py` |
| os dez portões e as alternativas | `validar.py` |
| fluxo, protótipo clicável, movimento, código | `funciona.py` |
| comparar com a original (`--lado`), lupa, situações | `conferir.py`; `acabamento.py --original TELA` |
| tela de um mod pronto | `adaptar.py` |

A pasta do jogo fica em `ferramentas/jogo.txt`, só com o caminho. `objetos.py` só enxerga as expansões instaladas nela; veja o que existe **antes** de inventar o conteúdo. Objeto recolorível sai com a cor original; se ele avisar que sai cinza, escolha outro, não invente uma cor.

O que elas não veem: gosto, clareza do ícone e o comportamento dentro do jogo. Isso é com você, com a pessoa e com o teste. Os tempos de animação foram lidos dos layouts originais; se uma animação não se comportar como esperado no jogo, compare o XML com o do layout `SetHoursDialog`.
