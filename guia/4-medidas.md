## 6. Cor

A base do jogo é uma família de azuis com luz de cima e da esquerda. É essa contenção que dá a cara dele. Para sair do azul, escolha antes o grau em `2-telas.md`.

**Use pelo papel, nunca pelo código.** `CORES` em `escultor.py`:

| Papel | Nome | Valor |
|---|---|---|
| Texto sobre azul claro | `texto` | `#0b246e` |
| Texto secundário, valores | `texto_suave` | `#163996` |
| Ícone em botão ou aba | `icone_claro` até `icone_claro_base` | `#ffffff` a `#cfe2ff` |
| Ícone marcado ou sobre fundo claro | `icone_marcado` | `#1e3478` |
| Moldura, da borda ao meio | material `moldura` | `#34548c` `#385a93` `#486daf` `#5d8bdb` `#89ccee` |
| Contorno externo, 1 px | `filete` | `#0a2250` |
| Placa | material `placa` | `#88aeea` nas pontas, `#addffa` no meio |
| Poço, onde ficam os itens | material `poco` | `#b2dcfa` `#a2c8ef` `#8db0e1` |
| Área funda para fileiras de botões | material `recesso` | `#30539b` a `#446fbf` |
| Quadro de item | material `quadro` | borda `#0f73c8`, `#cbe7ff` a `#adcff7` |
| Selecionado | `quadro(marcado=True)` | `#5f84dc` a `#d6faff`, contorno e brilho brancos |
| Ligação entre um item e o que ele controla | material `fio` | `#64c8ff` com núcleo `#9be6ff` |

Regras:

- **Branco é seleção.** Contorno branco significa "este está marcado". Não use em mais nada.
- **Ciano brilhante é ligação ou alvo**, e aparece em um lugar por vez.
- **A cor forte vem do conteúdo**: a madeira, o tecido, a foto do objeto. A interface fica quieta em volta.
- Precisa de uma cor nova (categoria, alerta)? `familia('c0392b')` devolve a escala com os mesmos degraus de luz do azul. Nos graus 0 e 2, use só no item, nunca na moldura ou na placa. No máximo uma por tela, e sempre junto de um ícone ou texto, para quem não distingue cores.
- Texto com contraste de 4,5 ou mais. O `conferir.py` mede.
- Desligado é a mesma peça com 42% de opacidade, não outra cor.
- Não copie cor de print: compressão e filtros do jogo mudam o tom.

**Camadas, sempre nesta ordem:** sombra para baixo e para a direita, moldura, placa, poço ou recesso, itens, ícone, selo. Pular uma camada é o que deixa a tela "chapada". Deixe 14 unidades livres à direita e embaixo da forma: sombra cortada na borda da imagem denuncia o mod.

## 7. Ícones

Ordem de busca, sem pular:

1. **O jogo já tem?** `python ferramentas/icones.py achar pasta,lixeira,desfazer` mostra os originais e onde são usados. O jogador já sabe o que eles significam: pasta é salvar, lixeira é apagar, asterisco é novo, coração é favorito. Nunca use um deles com outro sentido.
2. **O item é um objeto do jogo?** Use a foto dele. No mod, o próprio jogo a gera (`Utilidades.Fotografar`, com `UIManager.GetThumbnailImage`); na prévia, `objetos.py foto MODELO`. É mais clara que qualquer pictograma e funciona com conteúdo de outros modders sem ninguém desenhar nada.
3. **Só então desenhe**, com `desenha()` e `icone()`.

Para desenhar um ícone que parece do jogo:

- Um **substantivo concreto**: cadeado, cadeira, pasta. Conceito abstrato (juntar, separar, aplicar) precisa mostrar o antes e o depois do objeto, como dois quadrados sobrepostos ou afastados por setas.
- **Silhueta cheia**, de uma cor. O que precisa de traço interno para ser entendido não serve.
- Detalhe interno só como furo, com 2 px ou mais no tamanho final.
- Desenhe em 400 px e reduza. `icone()` põe o volume: branco em cima, azul bem claro embaixo, sombra curta.
- Todos do mesmo grupo com a mesma medida (16 a 20 num botão redondo de raio 14) e o mesmo peso.
- **Botão que liga e desliga** (favorito): marcado usa `disco(..., claro=True)` com ícone azul-marinho. Só trocar o aro quase não se percebe.
- **Ocultar** é uma seta que aponta para onde o painel vai; oculto, a mesma seta virada, no mesmo lugar.
- Bons originais do Modo Compra: vaso `597baa6c`, planta `72bedfb2`, palmeira `f37625eb`, moeda `33d2fe4a`.
- **Teste do nome:** mostre o ícone sozinho, em tamanho real. Se você precisa explicar, troque.
- Todo ícone tem dica: um verbo na primeira linha ("Juntar"), o efeito na segunda ("As marcadas ficam com a mesma cor").

Trava: `python ferramentas/icones.py conferir a.png b.png …` precisa dizer "ícones aprovados" (um grupo por vez), e a folha precisa ser olhada em tamanho real, não só ampliada.

**Selo** (cadeado, letra, número) vai num canto do item, num círculo branco de raio 6 com contorno azul. Dois selos usam cantos opostos, para não encostarem no vizinho.

## 9. Forma e medidas

### Acabamento: o que se mede em toda tela

`python ferramentas/acabamento.py MOD.package` mede tudo isto na imagem pronta, e o portão 2 reprova. Depois dele, olhe com `--lupa`: canto por canto, cada aba, cada sombra, cada texto.

**Espaço**
- Texto: 6 livres nos lados, 4 em cima e embaixo, até qualquer borda, moldura ou curva. Título perto de topo abaulado: meça a partir da curva naquele ponto, não do topo do painel. Dois textos na mesma linha: 6 entre eles; número dentro de selo: 2.
- Vãos iguais entre coisas iguais. A sobra do último item até a borda é igual à do primeiro.
- Números alinhados pela direita, com o rótulo na mesma linha. Nome e preço têm lugar para o **maior** texto, não para o do exemplo.
- Centro é o do que se vê, não o da caixa. Ícone e número em círculo: olhe em 4x.

**Encaixe**
- Aba ligada e folha são uma coisa só: zero linha entre as duas. Com peça original, use a ordem das camadas 4, 5 e 6; desenhada, `Tela.abas()`. Nenhuma aba passa da borda da folha.
- Dois corpos se tocam pela dobradiça. Botão da borda nasce de uma saliência do contorno.
- Peça redonda ou seta se amplia por igual; só moldura estica pelo meio.

**Item marcado**, o estado que mais denuncia. Olhe-o em 4x em **toda** alternativa:
- Um sinal só, em volta do item **inteiro**. Contorno que envolve a figura e some atrás da etiqueta dela deixa o item meio marcado.
- O sinal cabe no espaço do item: 2 a 3 de folga até o vizinho, a borda da lista e a rolagem. Ele não corta as linhas das colunas: elas param antes ou continuam por dentro.
- Mesma linguagem do jogo: folha em relevo, ou brilho macio. Nunca contorno branco grosso, nem dois sinais juntos (contorno e troca de cor).
- O conteúdo não muda de lugar nem de tamanho, e os números continuam na coluna dos outros.

**Sombra e luz**
- A luz vem de cima e da esquerda. A sombra cai de 1 a 4 para baixo e para a direita, macia, em azul-marinho (`#10162e`), com 30 a 45% de força. Nunca preta, nunca para cima.
- Todo objeto apoiado tem sombra de contato: escura e estreita onde encosta, sumindo em até 14. O centro dela fica **na linha onde o objeto toca o chão**; 5 abaixo e o objeto já flutua. O medidor não vê isso: olhe em 4x cada pé, roda e base.
- A sombra termina em zero **dentro** da imagem. Se ela toca a borda da textura, aparece um corte reto. Deixe 14 de folga, ou apare de propósito numa parede ou moldura.
- Uma sombra por peça. Sombra da prateleira não sai da prateleira; sombra do toldo cai no que está atrás dele.
- Relevo tem três partes: fio escuro, quina clara em cima, corpo em degradê curto. Faltou uma, parece adesivo.

**Peso das cores**, na tela inteira: luz média entre 0,47 e 0,85; escuro até 30%; marrom até 32%; cor viva até 45%. A cor vem do conteúdo, o painel é o descanso.

### Formas

Estas medidas são do painel lateral. Para outra família, meça a referência dela com `ts3.py tela` e `ts3.py medir`.

- Painel lateral com 335 de largura; quadro de 88 a cada 96; aba de 50x50 na textura; canto externo de 11; canto de poço e quadro de 8. Para diálogo, comece por `Tela.dialogo()`. Ao lado de um painel do jogo, copie a curva dele.
- **Curvas:** as laterais mudam de largura em S longo, com tangente vertical nas duas pontas. A curva de baixo é a de cima espelhada. Sem arco único, sem chanfro reto.
- **Ao lado de um painel do jogo:** meça o contorno dele, repita a mesma inclinação e raio, e passe a sua peça por baixo da borda dele. As suas linhas coincidem com as linhas dele.
- **Objeto redondo ou irregular** não tem canto de painel: visto e X ficam no contorno dele, em baixo à direita e em cima à direita, na mesma ordem de sempre.
- **Linha inclinada** se desenha com `t.segmento()`: o layout não gira imagem. Linha que muda durante o uso é uma fila de pontos, cada um na sua janela.
- Botão redondo da borda fica numa saliência do contorno, soldada com `une(…, 6)`, nunca metade para fora de uma borda reta.
- Espaços: 8 entre itens iguais, 14 entre grupos. Dois espaços bastam para a tela inteira.
- Fontes do jogo por id (`FONTE`): título 11 ou 12, texto 10, legenda 9. Texto curto, com as palavras que o jogo já usa.
- Uma tela, uma ação principal. O que o jogador usa sempre fica visível; o resto fica a um clique, nunca em atalho secreto.

| Textura original | Começo do id |
|---|---|
| Painel do Criar um Estilo | `e0ed38c3` |
| Painel do CAS | `57b55d94` |
| Aba vertical: normal, marcada | `416d061a`, `74767973` |
| Orbe azul | `ea3bde17` (raio 43,5 em 101 px) |
| Botão redondo pequeno: normal, marcado | `144e813f`, `dde09700` |
| Pasta de salvar, lixeira | `0de16a4e`, `61451b37` |
