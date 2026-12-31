// Exemplo: mostra o painel enquanto o Criar um Estilo está aberto.
using System;
using Sims3.SimIFace;
using Sims3.UI;
using Sims3.UI.CAS;

[assembly: Tunable]

namespace Exemplo.Painel
{
    public class Inicio
    {
        // O jogo só carrega a classe porque existe um XML de ajuste com o nome dela
        [Tunable]
        protected static bool kLigar;

        const uint kPainel = 0x7E570000, kOk = kPainel + 3, kAba = kPainel + 0x10, kQuadro = kPainel + 0x100;
        static Layout sLayout;          // guarde a referência, senão o jogo descarta o layout
        static WindowBase sPainel;
        static bool sFalhou;
        static int sAba, sQuadro;

        static Inicio() { World.OnWorldLoadFinishedEventHandler += new EventHandler(AoCarregar); }

        static void AoCarregar(object sender, EventArgs e)
        {
            // Exceção aqui trava o carregamento do mundo
            try
            {
                sPainel = null; sFalhou = false;
                WindowBase topo = UIManager.GetUITopWindow();
                topo.Tick -= new UIEventHandler<UIEventArgs>(AoPassarQuadro);
                topo.Tick += new UIEventHandler<UIEventArgs>(AoPassarQuadro);
            }
            catch (Exception) { }
        }

        static void AoPassarQuadro(WindowBase w, UIEventArgs a)
        {
            if (sFalhou) return;
            try
            {
                CASCompositorController estilo = CASCompositorController.Instance;
                bool aberto = estilo != null && estilo.Visible;
                if (aberto && (sPainel == null || sPainel.Disposed)) Criar();
                if (sPainel != null && !sPainel.Disposed && sPainel.Visible != aberto) sPainel.Visible = aberto;
                Utilidades.SegurarCenario(sPainel, false);
            }
            catch (Exception ex)
            {
                sFalhou = true;         // avisa uma vez só, não a cada quadro
                StyledNotification.Show(new StyledNotification.Format("Painel: " + ex, StyledNotification.NotificationStyle.kSystemMessage));
            }
        }

        static void Criar()
        {
            WindowBase topo = UIManager.GetUITopWindow();
            sLayout = UIManager.LoadLayoutAndAddToWindow(ResourceKey.CreateUILayoutKey("ExemploPainelLayout", 0), UICategory.CAS);   // dicas e diálogos ficam por cima
            sPainel = topo.GetChildByID(kPainel, true);
            if (sPainel == null) throw new Exception("layout não carregado");
            for (uint i = 0; i < 2; i++) Botao(kAba + i).Click += AoClicarAba;
            for (uint i = 0; i < 6; i++) Botao(kQuadro + i).Click += AoClicarQuadro;
            Botao(kOk).Click += AoClicarOk;
            Marcar();
            // a janela de predefinições do jogo tem 352 de largura; o Tiny UI Fix a amplia, e nós acompanhamos
            Utilidades.Escalar(sPainel, 412f, CASCompositorController.Instance.GetChildByID(0x15000, true), 352f);
        }

        static Button Botao(uint id)
        {
            Button b = sPainel.GetChildByID(id, true) as Button;
            if (b == null) throw new Exception("botão ausente 0x" + id.ToString("X8"));
            return b;
        }

        static void Marcar()
        {
            for (int i = 0; i < 2; i++) Botao(kAba + (uint)i).Selected = i == sAba;
            for (int i = 0; i < 6; i++) Botao(kQuadro + (uint)i).Selected = i == sQuadro;
        }

        static void AoClicarAba(WindowBase b, UIButtonClickEventArgs a) { sAba = (int)(b.ID - kAba); Marcar(); }
        static void AoClicarQuadro(WindowBase b, UIButtonClickEventArgs a) { sQuadro = (int)(b.ID - kQuadro); Marcar(); }
        static void AoClicarOk(WindowBase b, UIButtonClickEventArgs a)
        {
            StyledNotification.Show(new StyledNotification.Format("Quadro " + (sQuadro + 1) + ", aba " + (sAba + 1), StyledNotification.NotificationStyle.kSystemMessage));
        }
    }
}
