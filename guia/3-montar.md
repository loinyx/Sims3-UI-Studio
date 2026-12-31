## Montar a tela

### A fábrica: da ideia ao desenho em minutos

Escreva **o que** a tela tem, e `ferramentas/fabrica.py` monta: moldura original esticada como o jogo estica, conteúdo só na área lisa dela, folga de 30% para outros idiomas, linhas alinhadas, item marcado inteiro, abas ligadas à página, fotos apoiadas com sombra. O que não cabe ela recusa, com a saída.

```json
{"nome": "ideia_c", "id": "0x7E570000", "tema": "jogo", "partes": [
  {"moldura": "bloco", "w": 300, "h": 170, "blocos": [
    {"tipo": "lista", "nome": "canteiro", "itens": [
      {"foto": "objeto:tomatoesWhole#tomatoWhole", "nome": "Tomate", "progresso": 1, "sub": "Colher"},
      {"foto": "objeto:apple#foodWhole", "nome": "Maçã", "progresso": 0.4, "sub": "3 dias"}]}]}]}
```

- `python ferramentas/fabrica.py molduras` mostra as molduras: janelas, painel lateral, gaveta, tira de canto, balão, livro, passaporte, álbum, quadro, papel, metal. A lista de blocos está no começo do arquivo.
- `tema`: `"jogo"`, `"lugar:NOME"` (cores tiradas do prédio ou objeto) ou três cores suas. Os contrastes já saem certos. Confira a amostra: se o lugar der uma cor sem graça, escolha você as três na foto dele.
- Livro, passaporte, álbum, quadro e metal não mudam de proporção, e livro e passaporte têm duas páginas: uma lista de blocos para cada.
- Sai também `Ids.cs`, com o número de cada janela, para o script usar. Os nomes são os que você deu.

### Componentes no material da cena

Quando a tela deixa o azul, **nenhum componente do jogo fica para trás em azul**. Botão, aba, barra, marcado, visto e X são refeitos no material do objeto. `python ferramentas/contexto.py` mostra a folha; escolha pelo que existiria ali:

| Cena | Botão principal / secundário | Aba | Confirmar pequeno | Nome, etiqueta | Marcado |
|---|---|---|---|---|---|
| madeira, couro, pedra | âmbar / creme | gaveta, tira de couro, laje | redondo com aro de latão | `m.nome()`: papel num rebaixo | nicho ou peça acesa |
| papel, livro, carta | couro / areia | fita ou couro, saindo de trás da página | lacre de cera | `m.etiqueta()`: papelão com ilhó | folha levantada com fio dourado |
| janela azul do jogo (`Material('jogo')`) | azul-claro / azul-fechado, os dois originais | as do jogo, `2-telas.md` | esfera com visto | texto simples | folha azul em relevo |
| latão, máquina | couro / creme | tecla | redondo claro | gravado | folha clara |

```python
from contexto import *
m = Material('madeira', '8a4a20')
c.comp(m.aba(110, 44, True), x, y)                  # antes da página: o pé fica escondido
c.botao_de(m, x, y, 170, 38, 'Aceitar', 'Aceitar\nEntra no diário do Sim', 12, True)   # o berço vem junto
c.controle('marcar', x, y, dica='Mostrar só as novas', tom='creme')
c.quadro(x, y, 54, escudo)                          # ícone no centro ótico do quadro de retrato
```

`exemplo/mural.py` monta uma cena inteira assim, em 60 linhas. Rode e olhe antes de fazer a sua; copie o método, nunca a tela.

#### Botão: o que faz parecer original

Uma pessoa reprovou uma tela quase pronta por três motivos: os botões estavam **pousados** na madeira, eram **todos iguais** às plaquinhas, e um tinha **a cor do fundo**. O que resolve:

1. **Forma do jogo, cor da cena.** O botão é sempre o original (`efcc8e0b`), vestido no tom que se destaca. Nunca uma tábua com texto. `c.botao_de(material, …)` já escolhe o par certo.
2. **Assentado, não pousado.** Berço do mesmo formato, 3 maior de cada lado, escuro em cima e com um fio de luz embaixo. O botão não projeta sombra na madeira: quem tem sombra é o berço.
3. **Três papéis, três caras.** Principal na cor quente, secundário no tom claro, e **informação nunca parece botão**: nome e legenda ficam rentes ou rebaixados, em papel, sem volume e sem sombra.
4. **Contra o fundo.** De olhos semicerrados, os botões são a primeira coisa que se acha no rodapé. `detalhes.py` reprova quando a cor do botão e a da superfície são parecidas.
5. **Alinhado à moldura.** O principal termina na mesma linha da borda do quadro de cima. Folga igual embaixo e do lado.

| Estado | No jogo | Reprovado |
|---|---|---|
| mouse em cima | acende e ganha um halo claro fino | escurecer, lavar até o texto sumir, mudar de cor |
| apertado | a mesma cor, mais funda, com a luz embaixo (`3bae25dd`) | azular um botão dourado, só mudar 1 pixel |
| desligado | perde a cor e o contraste, mantém a forma (`7e688206`) | sumir, ou só ficar um pouco mais claro |
| marcado | peça própria, inteira em volta do item | uma borda fina de um lado |

`detalhes.py` mede os quatro. Olhe também a linha do material em `python ferramentas/contexto.py`, com os quatro lado a lado.

#### Controles que o jogo já tem

Não desenhe um deslizante parecido: copie o do jogo, que já sabe arrastar, digitar, abrir e responder ao teclado. `python ferramentas/controles.py` mostra todos em quatro cores.

| Para | `c.controle(...)` | No script |
|---|---|---|
| sim ou não, valendo na hora | `'marcar'` | `Click`, `Selected` |
| uma entre 2 a 4, todas à vista | `'opcao'`, uma por linha | `Click`, `Selected`; desmarque as irmãs |
| uma entre 5 ou mais | `'lista'` | `SelectionChange`, `ValueList` |
| quantidade aproximada (volume, tamanho) | `'deslizante'` | `SliderValueChange`, `Value`, `MinValue`, `MaxValue` |
| número exato e pequeno | `'contador'`, com o número ao lado | `SpinnerValueChange`, `Value` |
| nome, procura | `'campo'` | `TextChange`, `Caption` |
| ação | `c.botao`, `c.botao_de`, `c.redondo_de` | `Click` |
| trocar de assunto | abas do jogo, `2-telas.md` | `Click` |
| muitos itens com foto | grade da fábrica, ou `('ItemGrid', TELA)` | |
| outro qualquer | `(CLASSE, TELA)`; ache a tela com `controles.py CLASSE` | `ts3.py api CLASSE` |

Fora do azul, passe `tom=`. Todos os controles da mesma tela usam o mesmo tom, e só a ação principal usa o tom quente. Cada um tem rótulo ao lado, no mesmo meio, e dica.

- **Um móvel só.** O que confirma mora **dentro** do objeto: na travessa da moldura, na gaveta, na capa. Uma segunda janela pendurada embaixo é outra tela.
- **Botão de canto tem berço.** Use a moldura original que já traz o recorte (`janela com x`, `dialogo com visto`), ou faça o rebaixo com `Material.encaixe`. Nunca pouse um botão redondo sobre o filete.
- **A cena responde à história.** Para cada objeto que não é item, nem controle, nem informação, escreva o que o jogador aprende com ele. Não aprende nada? Tire.

**Coisas de verdade não são iguais.** Num mural, estante ou livro:
- Papéis da mesma parede variam: tamanho, tom, borda rasgada, tacha, um canto dobrado. **Não incline a folha**: o jogo não gira texto, e texto reto em papel torto parece colado por cima. Seis cartões idênticos viram grade.
- O que falta ganhar aparece como plaquinha vazia com nome. Silhueta sozinha ninguém reconhece: use `"falta": true` na fábrica, que põe a silhueta na cor do tema, sempre com o nome embaixo.
- A foto precisa se ler no tamanho final: objeto escuro ou fino vira borrão em 40x40. Gire (`objetos.foto(nome, lado, giro, inclina)`), aumente ou troque.
- Muitos objetos recoloríveis saem cinza. Fotografe os candidatos com `objetos.py folha a,b,c` **antes** de escrever a história em volta deles.

**A fábrica é o chão, não o teto.** Ela garante espaço e encaixe, não ideia. Na alternativa fiel e nas repensadas, ela pode dar a tela inteira. Na livre e na imersiva, use-a para o conteúdo e desenhe o cenário e o gesto central com `montador.py` e `escultor.py`: `fabrica.monta(d, pasta, antes=minha_cena)`. Se três letras saíram iguais trocando a moldura, faltou pensar no produto: volte à tabela das formas.

### Grade apertada

Nomes compridos lado a lado brigam: cada caixa quer 30% de folga, e os vãos têm de ser iguais. Nesta ordem: menos colunas; nome em duas linhas (a fábrica faz sozinha); cartão mais estreito com o mesmo passo. Correntes e diagramas com tamanhos diferentes: deixe a fila mais longa ditar o passo e não ponha a de nome comprido encostada na margem.
