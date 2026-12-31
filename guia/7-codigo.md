## 10. Regras técnicas do jogo

**Pacote e carregamento**
- Tipos: layout `0x025C95B6`, PNG `0x2F7D0004`, XML `0x0333406C`, script `0x073FAA07`, nomes `0x0166038C`. Instância = FNV64 do nome em minúsculas.
- O jogo só executa a classe se existir um XML com instância FNV64 de `Namespace.Classe`, uma variável `[Tunable]` nela e `[assembly: Tunable]`.
- Exceção em `OnWorldLoadFinished` trava o carregamento. Proteja com `try` e avise uma vez só, com `StyledNotification`.
- C# 3 e .NET 2: sem `async`, sem `$"..."`, sem XPath.

**Layout**
- **Um elemento por linha**, como nos originais. Numa linha só, o jogo não carregou.
- `Area` é `esquerda,cima,direita,baixo`, relativa à janela de fora. Valores negativos são distância da borda direita ou de baixo.
- **Ordem das 8 imagens de um botão:** normal, desligado, mouse em cima, apertado e as mesmas quatro para marcado. Trocar a segunda com a terceira é o erro mais comum.
- **Presa numa borda da tela ou da janela de fora:** o efeito `SimpleLayout` com `Anchor`, somando 4 esquerda, 8 direita, 1 cima, 2 baixo. 13 estica na largura; 10 prende embaixo à direita. `CenterInParentLayout` centraliza.
- `WindowFlags`: 1 visível, 2 ativo, 0x10 ignora o mouse, 0x400 recorta.
- Prefixo de nomes e faixa de ids só seus.

**Script**
- Carregue com `UIManager.LoadLayoutAndAddToWindow(chave, UICategory.CAS)`, e não direto na janela do topo: assim dicas e diálogos ficam por cima. Guarde o `Layout` numa variável estática.
- Chame `MoveToFront()` do fundo para a frente. Não confie só na ordem do XML.
- Trocar imagem: `StdDrawable[ControlStates.kNormal]`; ícone: `(botao.Drawable as MultiDrawable)[1] as IconDrawable`; miniatura: `ImageDrawable.Image`.
- Diálogos rodam em `Simulator.AddObject(new Sims3.UI.OneShotFunctionTask(...))`, nunca direto no clique.
- Dados do save: `[PersistableStatic]` num `string` com XML resiste a mudanças de versão.
- **Interface aumentada (Tiny UI Fix):** compare a largura atual de uma janela original vizinha com a largura dela no layout do jogo e aplique essa razão às suas janelas e à escala dos ícones, uma vez, ao criar.
- **Com o cursor sobre o painel, o cenário não pode receber o mouse**: `UIManager.GetSceneWindow().IgnoreMouse`. Libere durante um arraste de cor e sempre que o painel fechar.
- Feche tudo o que você liga: eventos, efeitos, câmera e bloqueio do cenário, também quando o jogador sai pelo caminho inesperado.

**Pronto para copiar:** `exemplo/Utilidades.cs` tem a escala do Tiny UI Fix, o bloqueio do cenário, a memória de painel oculto, o catálogo por XML e a foto de objeto. Dúvida sobre uma classe do jogo: `ts3.py api CLASSE filtro`, nunca de memória.

**Regras fora da interface.** Contas, listas, limites e desfazer ficam em `MODLogica.cs`, sem `Sims3.UI`. `MODTeste.cs` roda no Windows: primeiro os casos que um jogador faz, depois 10 000 cliques ao acaso conferindo a cada um o que nunca pode ser falso (total igual à soma, nada negativo, todo passo se desfaz). O script da tela só chama a lógica e redesenha: `Mudou()` lê o estado inteiro e pinta tudo, então a tela nunca discorda da conta. Modelo: `exemplo/ExemploLogica.cs` e `ExemploTeste.cs`.

**O que o portão 9 procura no código:** quadro ou carregamento sem `try`, evento ligado e nunca desligado, cenário bloqueado e nunca liberado, clique que atravessa, botão do layout que ninguém trata, erro engolido em silêncio, C# que o jogo não aceita.

**Conteúdo de outros modders**
- Categorias e itens vêm de XML, não do código. `new Sims3.SimIFace.CAS.KeySearch(0x0333406C)` percorre os XML de todos os pacotes; filtre por um grupo seu (FNV32 de um nome).
- Obrigatório é o mínimo: nome e lista de itens. Ícone, ordem e nomes de áreas têm padrão automático.
- Trate a falta: item não instalado (`World.ResourceExists`), ícone ausente, categoria vazia, mais itens do que cabem.
