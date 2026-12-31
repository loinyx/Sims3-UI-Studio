// Roda no Windows, sem o jogo. O validar.py compila, executa e exige "cliques: N" com N >= 10000.
using System;
using Exemplo.Painel;

static class Teste
{
    static void Certo(bool ok, string oque) { if (!ok) { Console.WriteLine("FALHOU: " + oque); Environment.Exit(1); } }

    static void Main()
    {
        // Os casos que um jogador faz de propósito
        Escolha e = new Escolha();
        Certo(!e.Desfazer(), "desfazer sem nada feito é recusado");
        Certo(e.Mudar(1, 3) && e.Aba == 1 && e.Item == 3, "mudar");
        Certo(!e.Mudar(1, 3), "escolher o mesmo não cria passo");
        Certo(e.Desfazer() && e.Aba == 0 && e.Item == 0, "desfazer volta ao que era");

        // Um macaco clicando em tudo, inclusive no que não existe
        Random r = new Random(7);
        const int kCliques = 20000;
        for (int i = 0; i < kCliques; i++)
        {
            int aba = e.Aba, item = e.Item;
            if (r.Next(3) == 0) e.Desfazer();
            else if (e.Mudar(r.Next(-1, 4), r.Next(-1, 9)))
            {
                int a = e.Aba, b = e.Item;
                Certo(e.Desfazer() && e.Aba == aba && e.Item == item, "todo passo se desfaz, clique " + i);
                e.Mudar(a, b);
            }
            Certo(e.Aba >= 0 && e.Aba < Escolha.kAbas && e.Item >= 0 && e.Item < Escolha.kItens, "escolha sempre existe, clique " + i);
        }
        Console.WriteLine("cliques: " + kCliques);
    }
}
