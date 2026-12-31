## 8. Movimento e som

Os tempos de botão, painel e troca foram medidos nos 655 layouts do jogo; o da câmera é uma recomendação. Use estes.

| Momento | Como o jogo faz | No kit |
|---|---|---|
| Mouse em cima do botão | brilho em 0,23 s | `botao()` já inclui |
| Painel aparece ou some | surge em 0,25 s e desliza com mola em 0,5 s | `efeitos=aparecer(dx, dy)` |
| Conteúdo troca dentro do painel | fade de 0,2 a 0,3 s | `aparecer()[:1]` na janela do conteúdo |
| Dica | some e surge em 0,1 a 0,25 s | a do jogo já faz |
| Câmera vai até o objeto | cerca de 1 s, acelera e freia | `RequestLerpToTarget` |

Regras:

- **Um relógio só.** Tudo que muda por causa de um clique começa no mesmo quadro e termina junto: item, ligação, amostra e objeto. Movimentos soltos parecem defeito.
- **Resposta imediata, acabamento depois.** O apertado aparece na hora; só o resultado anima.
- O painel sai **de trás do vizinho ou da borda** onde está preso, e volta pelo mesmo caminho. Ao ocultar, o botão que o traz de volta não sai do lugar.
- Clicar de novo no meio da animação inverte dali. Nada recomeça do zero, nada trava o clique.
- Arrastar segue o cursor sem atraso; a animação só existe ao soltar.
- Ação recusada (item travado) responde: um tremor curto e o som `ui_error`. Silêncio parece defeito.
- Nada pisca nem gira sem parar. Um elemento respirando devagar por tela, no máximo.
- Sons do jogo, com `Audio.StartSound`: botão comum `ui_tertiary_button`; confirmar `ui_primary_button`; abrir e fechar painel `ui_softwindow_open`, `ui_softwindow_close`; pegar e soltar cor `ui_style_pickup`, `ui_style_plop`; salvar `ui_style_save`; apagar `ui_style_delete`. Botão com som próprio no layout não precisa de outro no script.

### Tabela de movimento

Todo toque do jogador tem uma linha em `PROJETO.md`, na seção **Movimento**. Ação sem linha é ação sem resposta.

| Ação | O que se move | Tempo | Som |
|---|---|---|---|
| Mouse em cima do item | o item clareia, o preço dele também | 230 ms | nenhum |
| Pôr no carrinho | o item afunda; a foto surge na cesta; o total troca | 250 ms, juntos | `ui_style_plop` |
| Ação recusada | o botão treme, a causa fica marcada | 240 ms | `ui_error` |

- Cada linha responde: o que confirma o toque **na hora**, o que mostra o resultado, e o que acontece se clicar de novo no meio.
- `funciona.py filme PASTA` desenha a abertura em 6 quadros (`movimento.png`). Nenhum quadro pode ter peça solta, texto antes do fundo ou salto.
- **Tela criativa se mexe como o objeto se mexeria**, com os tempos do jogo: a fruta salta do caixote para o carrinho e assenta (250 ms), o círculo de caneta se desenha (240 ms), a prateleira recebe o produto que estava em vulto, a página vira. Um gesto só por tela; o resto usa clarear, afundar e crescer, como sempre.
- **Conte as reações:** mouse em cima, apertar, soltar, marcar, desmarcar, recusar, abrir, fechar, trocar de aba, chegar ao limite. Dez linhas na tabela, no mínimo as que a tela tem. Nenhuma pode faltar por ser "pequena".
- **Clique repetido e rápido** no meio de qualquer animação: a nova parte de onde a antiga está. Nada pisca, nada volta ao começo, nada fica preso.
- O protótipo imita os tempos; mola e som só se confirmam no jogo. Diga isso.
