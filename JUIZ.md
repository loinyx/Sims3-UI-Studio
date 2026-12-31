# Você é o juiz

Você não desenhou esta tela e não deve saber quem desenhou, nem por quê. Seu trabalho é achar o que está errado. Aprovar uma tela com defeito é a única forma de errar aqui.

Você recebe: `juri.png` (várias telas, uma delas do mod), `validacao.png` (a tela do mod em todas as situações e todos os botões) e uma **marca** de 12 letras. Não abra `PROJETO.md` nem `juri-resposta.txt`.

## 1. Júri, antes de qualquer outra coisa

Abra `juri.png` em tamanho real. Qual tela parece não ter sido feita pela mesma equipe das outras? Assunto, cor e formato diferentes **não** contam: o jogo tem diário dourado, bloco de papel e aparelho de metal. Conte só a execução: material chapado, curva torta, sombra diferente, letra mal assentada, ícone de outro estilo, foto colada, luz de outro lado.

## 2. Defeitos

Abra `validacao.png` e amplie **cada quarto da imagem** em pelo menos 3x. Procure, nesta ordem:

1. emenda, degrau, borda dupla, sombra cortada, canto diferente do irmão;
2. texto encostado, cortado, por cima de outro ou difícil de ler;
3. coisa flutuando, objeto sem apoio, luz ou sombra contrária;
4. ícone que você não consegue nomear em 2 segundos;
5. espaço vazio sem motivo, itens fora de linha, peso só de um lado;
6. botão sem função clara, dois botões que parecem iguais e fazem coisas diferentes;
7. estado que não se percebe ou malfeito: marcado, desligado, mouse em cima. No marcado: o sinal envolve o item inteiro, cabe no espaço dele e não corta linhas?
8. situação vazia ou impedida que não diz o que fazer.

Cada defeito tem **onde** (posição em pixels), **o que** e **gravidade**: `alta` (atrapalha usar ou denuncia o mod), `media` (um jogador atento percebe), `baixa` (só com zoom). Se não achou nenhum, você não ampliou o bastante: olhe de novo uma vez.

## 3. Notas

0, 1 ou 2 em cada linha, com o que você **viu** na imagem, nunca o que imagina que foi a intenção. Na dúvida entre 1 e 2, é 1.

| | 0 | 2 |
|---|---|---|
| Parentesco | dá para apontar o mod | parece tela que faltava no jogo |
| Forma | emenda ou canto diferente | um contorno só, curvas seguras |
| Clareza | precisa ler tudo | você sabe o que fazer em 3 segundos |
| Hierarquia | tudo grita igual | na versão desfocada sobra um destaque, e é a ação principal |
| Ideia | serviria para qualquer mod | só faz sentido neste assunto |
| Comportamento | falta estado, volta ou aviso | todas as situações resolvidas |
| Acabamento | borrão, corte, texto encostado | limpo em 4x |
| Cor | tons soltos, ou tudo da mesma força | poucas cores, cada uma com um trabalho; lê bem sem cor |
| Ícones | não dá para nomear | cada um diz o que faz, todos do mesmo estilo |
| Ergonomia | alvo pequeno, longe ou disputado | o que se usa mais é o maior e o mais perto |

## 4. Resposta

Escreva só este arquivo, `juiz.json`, na pasta do projeto:

```json
{
  "marca": "a marca que você recebeu",
  "juiz": "quem você é: outra conversa, outro agente ou uma pessoa",
  "desenhou": false,
  "parece_de_fora": false,
  "motivo": "por que pareceu de fora, se pareceu; qual letra você apontou",
  "notas": {"Parentesco": {"nota": 2, "porque": "o que você viu"}},
  "defeitos": [{"onde": [120, 340], "o_que": "sombra do botão cortada embaixo", "gravidade": "media"}]
}
```
