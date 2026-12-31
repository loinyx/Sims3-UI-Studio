## O que nunca muda, em nenhuma tela

1. **É um objeto, não uma página.** Toda tela tem borda, espessura, luz de cima e da esquerda e sombra curta. Até o relatório da faculdade é uma folha de papel com sombra.
2. **Contorno abaulado para fora.** No diálogo, o meio do topo e o da base ficam mais para fora que os cantos, cerca de 3% da largura (9 em 300, 19 em 650). A placa acompanha e tem um clarão no centro. O painel lateral do CAS é outro caso: o topo desce da esquerda para a direita. Retângulo reto só em papel, tela de computador e celular.
3. **O visto mora no canto de baixo, à direita.** Dos 60 diálogos com esfera azul de confirmar, os 60 a colocam ali. Quase sempre tem 56x56, sobre uma saliência do contorno. O cancelar fica à esquerda dela, menor.
4. **O X de fechar fica no canto de cima, à direita**, com 32x32, **dentro do recorte** que a moldura traz para ele. Medido em 8 telas do jogo com a janela `04c6a16b`: 51 da direita, 18 do topo. Na lateral `57b55d94`: 55 e 35. Há moldura em toda a volta; se um pedaço da bolinha passa da borda, está errado. Moldura sem recorte não leva X: use o visto ou um botão "Fechar". Tela só de consulta usa o X ou o visto, não os dois.
5. **Título em cima, à esquerda**, a cerca de 25 por 19 unidades do canto, em azul-marinho `#0b246e`. É a cor de texto mais usada do jogo.
6. **O conteúdo fica num poço**, mais claro ou mais fundo que a placa. Nunca solto na placa quando é uma lista.
7. **Botões de ícone são redondos ou quadrados**: 32, 42, 64, 40, 50 e 56 são os tamanhos mais comuns, nessa ordem. Botão largo é para palavra: 35 de altura, 120 a 200 de largura.
8. **Botões iguais ficam colados ou quase**: 0 a 5 unidades entre eles, porque a própria imagem já tem folga.
9. **O jogo continua visível.** Painel de trabalho encosta numa borda da tela; só diálogo ocupa o meio.

## Coerência: a tela funciona como o jogador espera

Tela bonita que se comporta diferente do jogo ainda parece mod. Estas regras valem para todas as telas do mesmo mod, juntas.

- **Mesma coisa, mesma cara, mesmo lugar.** Salvar tem um ícone, uma posição e um som no mod inteiro. Faça uma tabela `ação, ícone, lugar, som, dica` em `PROJETO.md` e consulte antes de criar cada botão.
- **Significados do jogo não mudam.** Visto aceita, X fecha sem aceitar, lixeira apaga, dado sorteia, setas duplas passam página. Escape vale o X.
- **Causa e efeito juntos.** O controle fica encostado no que ele muda, ou ligado por uma linha. Se o jogador precisa procurar o resultado, a posição está errada.
- **Resultado ao vivo** no objeto ou no Sim, sempre que der. O jogo quase não usa "aplicar".
- **Nada se perde sem volta.** Desfazer para o que é rápido; pergunta curta só para o que não tem volta.
- **Uma ação principal por tela**, a maior e a mais próxima do canto do visto.
- **O que não pode ser usado explica o porquê** na dica: "Escolha uma peça primeiro".
- **Três níveis de leitura:** em 1 segundo, o que é esta tela; em 3, o que está selecionado; em 10, tudo o que dá para fazer.
- **Vazio é um convite**: uma frase e o botão que resolve, nunca um poço em branco.
- **Palavras do jogo**: "família", "lote", "Simoleons", "Modo Compra". Frase curta, sem ponto de exclamação e sem termo técnico.
- **Primeira vez sem manual.** Se precisar de tutorial, o desenho ainda não está pronto. No máximo um balão.
