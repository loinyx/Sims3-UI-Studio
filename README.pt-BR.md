# Parece do Jogo: um kit de interfaces para mods do The Sims 3

[Read in English](README.md)

Um kit que permite a uma IA criar interfaces para mods do The Sims 3 **com as peças do próprio jogo**: molduras, botões, abas, cores, letras e objetos, medidos na sua instalação. Você conta o que o jogador vai poder fazer. Recebe cinco desenhos prontos para escolher.

![Tela de quem gerencia uma academia, com o salão, os preços, a equipe e uma esteira quebrada](docs/imagens/academia-d.png)

## Por que ele existe

Estou cansado de ver novos mods saindo, cada um com uma interface, e nada combinando. Um tem uma janela preta e lisa, outro parece um site, outro é uma caixa cinza de outra década. Cada um pode ser um ótimo mod. Juntos, fazem o jogo parecer um monte de programas diferentes.

Não culpo quem faz mods. O The Sims 3 nunca veio com um kit de interface. Para fazer uma tela que combine, é preciso tirar texturas dos arquivos do jogo, adivinhar tamanhos e cores e aprender design, além de aprender a fazer o mod. É normal que quase todo mundo pule essa parte.

Então este kit cuida dela. **Se todo mod parte das mesmas peças originais, mods de pessoas que nunca se falaram combinam entre si, e combinam com o jogo.**

## Exemplos

Os dois conjuntos abaixo saíram de pedidos curtos, em palavras comuns. São **prévias de desenho**, não mods prontos: nada aqui rodou dentro do jogo ainda.

### "Uma academia: precisa se inscrever para usar os aparelhos, pagar por semana ou por mês, e dá para gerenciar a sua"

| Fazer a matrícula | Uma caderneta de treino |
|---|---|
| ![Janela de matrícula com passe do dia, plano semanal e mensal](docs/imagens/academia-a.png) | ![Caderneta com carteirinha e os carimbos da semana](docs/imagens/academia-b.png) |
| **Avisos pequenos durante o jogo** | **A tela inteira como um vestiário** |
| ![Três janelas pequenas: usar a esteira, treino em andamento, esteira quebrada](docs/imagens/academia-c.png) | ![Armários com os planos em prateleiras, toalhas e suco](docs/imagens/academia-e.png) |

A imagem do topo da página é a quinta, para quem é dono da academia.

### "Um clube de pesca: o que já peguei, onde e com que isca pego o resto, e um torneio semanal"

| Perto do jogo original | Só o que falta neste lago |
|---|---|
| ![Grade com 21 peixes e silhuetas dos que faltam](docs/imagens/pesca-a.png) | ![Janela pequena com três peixes que faltam e a isca de cada um](docs/imagens/pesca-b.png) |
| **Que peixe é isca de qual** | **A parede do clube, com os troféus** |
| ![Correntes que ligam a isca ao peixe](docs/imagens/pesca-c.png) | ![Parede de madeira com peixes em placas, lousa e baú](docs/imagens/pesca-d.png) |

![Diário de pesca aberto na página do peixe-espada](docs/imagens/pesca-e.png)

Os peixes, as iscas, os lugares e os níveis vêm dos dados do jogo. Alguns nomes foram traduzidos à mão nestas prévias e não são os oficiais: "Vairão", por exemplo, no jogo é Lambari.

## Como funciona

1. **Ele mede o seu jogo.** As ferramentas leem as telas e texturas originais da sua instalação. Cores, tamanhos e tempos de animação vêm de lá, não da memória da IA.
2. **Toda tela nasce de uma tela de verdade.** A IA acha a tela do jogo que faz o trabalho mais parecido, abre peça por peça e monta a partir dela. O que não existe é desenhado nos mesmos materiais.
3. **São cinco ideias, não cinco cores.** Uma é fiel ao jogo, duas repensam o pedido, uma vira um lugar ou objeto, e uma troca a pele inteira pelo tema. Um programa recusa ideias com contornos parecidos demais.
4. **Programas medem o resultado.** Sombra cortada, ícone torto, contraste fraco, espaço desigual, texto sem folga para outros idiomas, botão que não reage.
5. **Outro revisa.** Uma segunda IA, que não desenhou a tela, olha os recortes ampliados e lista os defeitos. Os desenhos só são liberados quando as duas listas estão vazias.
6. **Você escolhe olhando.** Diga uma letra ou misture: "a B com o carrinho da D".
7. **Depois vira mod.** O guia segue por todas as situações da tela, um protótipo clicável, um teste com quem nunca a viu, o código e um roteiro para conferir dentro do jogo.

Também dá para trazer **um mod que já existe**. O kit redesenha a tela, mantém todos os controles que o script do mod procura e grava em outro arquivo. Se o mod não for seu, peça autorização antes de publicar.

## Como começar

Você precisa de:

- The Sims 3 no Windows
- Python 3.9 ou mais novo
- Uma IA que leia arquivos e rode comandos, como Claude Code, Codex ou Cursor
- .NET Framework 3.5, só quando chegar na etapa do código

1. Baixe este repositório e instale as duas bibliotecas:

   ```
   pip install pillow numpy
   ```

2. Crie o arquivo `ferramentas/jogo.txt` só com o caminho do seu jogo, por exemplo `C:\Program Files (x86)\Origin Games\The Sims 3`.

3. Confira se ele consegue ler o jogo:

   ```
   python ferramentas/fabrica.py molduras
   ```

   Ele grava uma imagem com as molduras originais dentro da pasta `jogo`.

4. Abra a pasta na sua IA e peça:

   > Leia o CLAUDE.md inteiro antes de começar, e cada parte de guia/ só na etapa dela. Siga as etapas e os portões do validar.py. Quero uma interface para o meu mod: [o que o jogador vai conseguir fazer]. Não entendo de design: me faça as perguntas e me mostre opções em imagem.

O [LEIA-ME.txt](LEIA-ME.txt) traz mais comandos e dicas de como criticar um desenho.

## O que tem aqui

| Pasta | O que é |
|---|---|
| `CLAUDE.md`, `AGENTS.md` | O que a IA lê primeiro |
| `guia/` | O guia de design, dividido por etapa para a IA ler só o que precisa |
| `ferramentas/` | Programas em Python que leem o jogo, montam telas e medem o resultado |
| `exemplo/` | Exemplos pequenos: um mural de madeira e um painel com o código |
| `REVISOR.md`, `JOGADOR.md`, `JUIZ.md` | Instruções para quem revisa, quem testa o uso e quem julga |

## Limites, sem enfeite

- **Ainda não foi testado dentro do jogo.** As prévias são desenhadas fora dele, com uma letra parecida. Servem para julgar o desenho, não o comportamento.
- Precisa de uma IA, e cinco opções bem acabadas gastam uma boa parte da cota dela.
- Ele faz interfaces. A jogabilidade do mod continua sendo sua.
- Em cenas com sala inteira, a sombra de objetos com a base suspensa pode sair fraca.

Testou e algo ficou estranho? [Abra uma issue](../../issues) com uma imagem. "Este canto está esquisito" já ajuda muito.

## Aviso legal

As ferramentas e o guia usam a [licença MIT](LICENSE): pode usar, modificar e compartilhar, mantendo o crédito. Ela não cobre a arte da EA nas imagens de exemplo.

Projeto de fã, sem ligação com a Electronic Arts nem aprovação dela. The Sims é marca da Electronic Arts. O repositório não traz arquivos do jogo: as ferramentas leem da sua cópia e guardam na pasta local `jogo`, que você não deve publicar. As imagens de exemplo mostram a arte do The Sims 3, que pertence à EA.
