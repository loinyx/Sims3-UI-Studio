// As regras do painel, sem nada de interface: por isso rodam e são testadas fora do jogo.
// O script do painel só chama estes métodos e depois desenha o que está em Aba, Item e PodeDesfazer.
using System.Collections.Generic;

namespace Exemplo.Painel
{
    public class Escolha
    {
        public const int kAbas = 2, kItens = 6, kPassos = 50;
        readonly List<int[]> mAntes = new List<int[]>();
        public int Aba, Item;

        public bool PodeDesfazer { get { return mAntes.Count > 0; } }

        // Devolve false quando a ação foi recusada: a interface treme e toca ui_error
        public bool Mudar(int aba, int item)
        {
            if (aba < 0 || aba >= kAbas || item < 0 || item >= kItens || aba == Aba && item == Item) return false;
            mAntes.Add(new int[] { Aba, Item });
            if (mAntes.Count > kPassos) mAntes.RemoveAt(0);
            Aba = aba; Item = item;
            return true;
        }

        public bool Desfazer()
        {
            if (!PodeDesfazer) return false;
            int[] v = mAntes[mAntes.Count - 1];
            mAntes.RemoveAt(mAntes.Count - 1);
            Aba = v[0]; Item = v[1];
            return true;
        }
    }
}
