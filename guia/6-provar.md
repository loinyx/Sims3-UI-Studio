## 11. Provar e entregar

```
python ferramentas/validar.py PASTA                              os dez portões
python ferramentas/funciona.py prototipo PASTA                  a tela clicável
python ferramentas/conferir.py MOD.package --foto print.png      a tela no lugar
python ferramentas/conferir.py MOD.package --lupa x,y,w,h        cada emenda, em 4x
python ferramentas/conferir.py --lado MINHA.png ID               cada material novo ao lado do original
python ferramentas/icones.py conferir icone1.png icone2.png      cada grupo de ícones
```

O validador mede o que se mede: textos cobertos ou cortados, contraste, folga para outros idiomas, clique disputado, botão sem dica, estados iguais, marcado que só muda de cor, tamanho em 1280x720, ids do script. O que ele não mede, você olha e responde por escrito em `PROJETO.md`:

- [ ] Abri as imagens **desta** versão, inteiras e em 4x
- [ ] Mesma ação, mesmo ícone, lugar e som em todas as telas do mod
- [ ] A luz vem de cima e da esquerda em todas as peças
- [ ] Na versão desfocada sobra um destaque só, e é a ação principal
- [ ] Cada ícone passa no teste do nome, em tamanho real
- [ ] Dá para ocultar, trazer de volta, desfazer e cancelar
- [ ] As cores do grau 3 vieram do quadro de referências, com a origem anotada
- [ ] Nada que o jogador fazia na tela original sumiu
- [ ] Funciona com conteúdo que eu não conheço: 0, 1, 7 e 200 itens

**cenas.json** troca o que está no layout, sem programar nada. Situação que não existe no seu mod leva uma frase com o motivo no lugar das mudanças:

```json
{"Vazio":  {"0x7E570100": {"visivel": false}, "0x7E570002": {"texto": "Escolha um produto"}},
 "Cheio":  {"0x7E570100": {"imagem": "fotos/apple.png"}, "0x7E570010": {"estado": "marcado"}},
 "Limite": {"0x7E570003": {"estado": "desligado"}, "0x7E570004": {"texto": "Faltam §12"}},
 "Oculto": "a tela é uma janela que para o jogo; o X já a fecha"}
```

**Roteiro no jogo**, num save descartável, com o jogo fechado na hora de instalar: abrir; passar o mouse em cada botão e ver a dica por cima; clicar em cada um; clicar rápido duas vezes; ocultar e trazer de volta; arrastar uma cor; desfazer; cancelar; confirmar; duplicar e usar o conta-gotas; salvar, sair e carregar; repetir com a interface aumentada.

Compare um print do jogo com a imagem aprovada. Diferença que você enxerga é defeito, mesmo que ninguém tenha reclamado. Registre em `jogo.json` só o que foi visto acontecer:

```json
{"marca": "a versão do pacote, em VALIDACAO.md", "prints": ["jogo1.png"], "abre": "ok", "dicas por cima": "ok", "todos os botões": "ok", "clique duplo rápido": "ok", "ocultar e voltar": "ok", "desfazer": "ok", "cancelar": "ok", "confirmar": "ok", "clique não atravessa": "ok", "salvar, sair e carregar": "ok", "interface aumentada": "ok", "1280x720": "ok", "igual à imagem aprovada": "ok"}
```

Quando não se aplica, `"ok"` com o motivo em `PROJETO.md`.

**Mensagem de entrega:** o que a tela faz, uma imagem, o que foi testado no jogo, o que não foi, e uma pergunta só, se houver decisão pendente.

### O fluxo e o jogador

`fluxo.json` é a prova de que a UX se sustenta. Para cada cena, diz aonde leva **cada** botão ligado. O validador percorre tudo e reprova botão que não faz nada, clique que não muda a tela, cena que nunca se alcança, beco sem saída, falta de volta e tarefa com mais de 7 cliques.

```json
{"inicio": "Vazio",
 "cliques": {"Vazio":   {"0x7E570100": "Um item", "0x7E570005": "fecha"},
             "Um item": {"0x7E570101": "Vazio", "0x7E570003": "Pago", "0x7E570005": "fecha"},
             "Pago":    {"0x7E570005": "fecha"}},
 "sem_volta": ["Pago"],
 "tarefas": {"Compre uma maçã": "Pago", "Você pegou por engano. Tire do carrinho": "Vazio de novo"}}
```

As tarefas usam as palavras do jogador, **nunca** o nome de um botão. "Compre o jantar gastando até §30" testa; "clique em Pagar" não testa nada. No mínimo três: a principal, consertar um engano e a situação impedida.

`python ferramentas/funciona.py prototipo PASTA` monta `prototipo.html`, a tela clicável com os estados, as dicas e o movimento. Use você primeiro. Depois entregue a página e `JOGADOR.md` a quem nunca viu a tela. Se essa pessoa hesitou, a tela está errada, não a pessoa: mude o desenho, nunca a tarefa.

Pergunte a si mesmo diante de cada botão: **o que o jogador acha que vai acontecer, o que acontece, e como ele percebe que aconteceu?** As três respostas precisam caber na imagem.

### O juiz

Quem desenhou já não enxerga os próprios defeitos. Por isso:

```
python ferramentas/validar.py PASTA --juri Shop HUDScrapbook BookPurchaseDialog     telas originais do mesmo grau e tamanho
```

Entregue a **outro agente ou conversa nova** só `JUIZ.md`, `juri.png`, `validacao.png` e a marca impressa. Não conte a ideia, não explique, não defenda. Corrija todo defeito `alta` e `media`, e peça novo julgamento: qualquer mudança no desenho invalida o anterior. Sem outro agente, peça à pessoa que abra uma conversa nova com esses arquivos; sem isso, o projeto fica "não julgado", e você diz isso.

### A rodada de ajustes (obrigatória)

Montou a primeira versão? Ela é o ponto de partida. Rode `python ferramentas/detalhes.py PASTA`: ele guarda a versão em `rodadas/1.png` e cria `ajustes.json`. Olhe a imagem **sete vezes, uma área de cada vez**, em tamanho real e desfocada, ao lado da tela original de onde ela nasceu:

| Área | Pergunta | Conserto comum |
|---|---|---|
| `ui` | Toda peça é do mesmo mundo? Todo botão parece botão e muda com o mouse? | trocar a peça pelo componente do material da cena |
| `ux` | Quem nunca viu sabe o que é, o que fazer, como voltar e como fechar? Sobra passo? | palavra mais clara, tirar uma escolha, mostrar o resultado antes de confirmar |
| `hierarquia` | De olhos semicerrados, o que vem em 1º, 2º e 3º? É essa a ordem de importância? | aumentar o 1º, baixar o contraste do 3º; nunca aumentar tudo |
| `espacamento` | Vãos iguais entre irmãos? O vão dentro do grupo é menor que o vão entre grupos? | 4 a 8 dentro, 12 a 20 entre grupos, a mesma margem dos quatro lados |
| `diagramacao` | Bordas, colunas e linhas de texto se alinham? Há buraco ou canto espremido? | puxar tudo para as mesmas 2 ou 3 linhas verticais |
| `profundidade` | O que é rebaixo, o que é plano, o que está na frente? Uma luz só? | botão no berço, foto com a sombra do modelo, item marcado mais alto |
| `integracao` | Parece uma peça só? Fica bem com o painel do jogo que está aberto ao lado? | seguir a curva e a borda do vizinho, repetir o material, a letra e o X dele |

Em cada área escreva `vi` (o que está errado, com lugar e medida) e `mudei` (o que fez). Corrija **no desenho**, gere e rode de novo. Se uma área já estava certa, `mudei` diz por que ficou, com a medida que prova; sete áreas certas de primeira quer dizer que você não olhou. Mostre à pessoa o antes e o depois.

O validador recusa a letra sem as sete áreas ou com a imagem igual à primeira. Depois da rodada vem o revisor, e o que ele achar abre outra.
