// Trechos prontos para copiar. Troque o namespace.
// Escalar e SegurarCenario vêm de um mod que já rodou no jogo; Catalogo e Fotografar compilam, mas confirme no seu.
using System;
using System.Collections.Generic;
using System.Xml;
using Sims3.SimIFace;
using Sims3.SimIFace.CAS;
using Sims3.UI;
using Sims3.UI.CAS;

namespace Exemplo.Painel
{
    public static class Utilidades
    {
        // ---- Lembrar no save se o jogador ocultou o painel. Um texto resiste a mudanças de versão ----
        [PersistableStatic]
        static string sGuardado;
        public static bool Oculto { get { return sGuardado == "oculto"; } set { sGuardado = value ? "oculto" : ""; } }

        // ---- Interface aumentada (Tiny UI Fix): chame uma vez, ao criar ----
        // vizinha: janela original que está aberta junto; larguraDela: a largura no layout do jogo; largura: a sua, no seu layout
        public static void Escalar(WindowBase painel, float largura, WindowBase vizinha, float larguraDela)
        {
            if (vizinha == null) return;
            Rect a = vizinha.Area, p = painel.Area;
            float razao = (a.BottomRight.x - a.TopLeft.x) / larguraDela / ((p.BottomRight.x - p.TopLeft.x) / largura);
            if (razao < 0.5f || razao > 4f || Math.Abs(razao - 1f) < 0.02f) return;   // já ampliado, ou medida estranha
            Aplicar(painel, razao);
        }

        static void Aplicar(WindowBase janela, float razao)
        {
            Rect a = janela.Area;
            janela.Area = new Rect(Inteiro(a.TopLeft.x * razao), Inteiro(a.TopLeft.y * razao), Inteiro(a.BottomRight.x * razao), Inteiro(a.BottomRight.y * razao));
            Button botao = janela as Button;
            MultiDrawable desenho = botao == null ? null : botao.Drawable as MultiDrawable;
            IconDrawable icone = desenho == null ? null : desenho[1] as IconDrawable;
            if (icone != null) icone.Scale *= razao;
            WindowBase filha;
            for (uint i = 0; (filha = janela.GetChildByIndex(i)) != null; i++) Aplicar(filha, razao);
        }

        static float Inteiro(float v) { return (float)Math.Round(v); }

        // ---- O clique no painel não pode atravessar para o cenário: chame a cada quadro (Tick) ----
        static bool sSegurando;
        public static void SegurarCenario(WindowBase painel, bool arrastandoCor)
        {
            bool sobre = false;
            if (painel != null && !painel.Disposed && painel.Visible && !arrastandoCor)
            {
                Vector2 p = painel.ScreenToWindow(UIManager.GetCursorPosition());
                Rect a = painel.Area;
                const float kMargem = 12f;   // protege antes de o cursor chegar à borda
                sobre = p.x >= -kMargem && p.y >= -kMargem && p.x <= a.BottomRight.x - a.TopLeft.x + kMargem && p.y <= a.BottomRight.y - a.TopLeft.y + kMargem;
            }
            if (sobre == sSegurando) return;
            WindowBase cenario = UIManager.GetSceneWindow();
            if (cenario == null) return;
            cenario.IgnoreMouse = sobre;
            sSegurando = sobre;
        }

        // ---- Conteúdo de outros modders: todos os XML do seu grupo, em qualquer pacote ----
        public static List<XmlElement> Catalogo(uint grupo, string elemento)
        {
            List<XmlElement> itens = new List<XmlElement>();
            foreach (ResourceKey chave in new KeySearch(0x0333406C))
            {
                if (chave.GroupId != grupo) continue;
                try
                {
                    XmlDocument doc = Simulator.LoadFromResourceKey(chave);
                    foreach (XmlNode no in doc.GetElementsByTagName(elemento)) itens.Add((XmlElement)no);
                }
                catch (Exception) { }        // um XML ruim não pode derrubar os outros
            }
            return itens;
        }

        // ---- Foto de um objeto do jogo numa janela mini() ----
        public static void Fotografar(WindowBase mini, string modelo)
        {
            Window janela = mini as Window;
            ImageDrawable quadro = janela == null ? null : janela.Drawable as ImageDrawable;
            if (quadro == null) return;
            quadro.Image = UIManager.GetThumbnailImage(new ThumbnailKey(UIUtils.GetModelResourceKey(modelo), ThumbnailSize.Medium));
            mini.Invalidate();
        }
    }
}
