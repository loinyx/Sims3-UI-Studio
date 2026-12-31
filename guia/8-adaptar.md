## Adaptar um mod pronto

### Adaptar um mod que já existe

O pedido é "deixa a tela deste mod bonita". O script dele procura cada janela por um número; a tela nova pode ser outra, mas os números precisam continuar lá. Assim não é preciso ter o código do mod.

1. `python ferramentas/adaptar.py MOD.package raiox`: desenha as telas dele, lista o que foge do padrão e grava `contrato.json`. Mostre `antes_1.png` à pessoa e pergunte o que incomoda.
2. O raio-x diz em que caso você está:
   - **tem tela própria**: siga abaixo;
   - **só usa diálogos do jogo**: já está no padrão. Uma tela própria é outro mod, com mudança no script; diga isso e pergunte se vale;
   - **sem script**: é uma troca de tela do jogo. Vale o mesmo caminho, e o contrato é com o script da EA.
3. Entenda o produto pelo contrato: o que é escolha, o que é resultado, o que só repete. Depois faça o `1-inventar.md` inteiro, com as 5 alternativas. Trocar a cor da tela antiga não é adaptar.
4. Desenhe a escolhida na fábrica e escreva `mapa.json`: cada nome novo aponta para o número antigo. Grades, campos de digitar e barras que o jogo preenche vão em `vivos`: deixe para eles um bloco `espaco` na tela nova. Eles mantêm o desenho antigo; olhe na prévia se combina. O que o script procura e o jogador não precisa vai em `esconder`.
5. `python ferramentas/adaptar.py MOD.package mapa.json desenho.package NOVO.package`: qualquer número perdido ou de outro tipo é erro, e nada é gravado.
6. Teste no jogo **todos** os botões da tela antiga. O kit não lê o script: se ele move janelas, troca imagens ou escreve texto enquanto roda, só o jogo mostra. Se algo quebrar, a saída é pedir o código ao autor.

O arquivo original fica intacto. Para publicar a versão nova do mod de outra pessoa, ela precisa autorizar: pergunte antes.
