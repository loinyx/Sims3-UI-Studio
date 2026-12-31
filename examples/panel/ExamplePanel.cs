// Example: shows the panel while Create a Style is open.
using System;
using Sims3.SimIFace;
using Sims3.UI;
using Sims3.UI.CAS;

[assembly: Tunable]

namespace Example.Panel
{
    public class Startup
    {
        // The game only loads the class because a tuning XML has its name
        [Tunable]
        protected static bool kEnabled;

        const uint kPanel = 0x7E570000, kOk = kPanel + 3, kTab = kPanel + 0x10, kFrame = kPanel + 0x100;
        static Layout sLayout;          // keep the reference, or the game throws the layout away
        static WindowBase sPanel;
        static bool sFailed;
        static int sTab, sFrame;

        static Startup() { World.OnWorldLoadFinishedEventHandler += new EventHandler(OnLoad); }

        static void OnLoad(object sender, EventArgs e)
        {
            // An exception here freezes world loading
            try
            {
                sPanel = null; sFailed = false;
                WindowBase top = UIManager.GetUITopWindow();
                top.Tick -= new UIEventHandler<UIEventArgs>(OnTick);
                top.Tick += new UIEventHandler<UIEventArgs>(OnTick);
            }
            catch (Exception) { }
        }

        static void OnTick(WindowBase w, UIEventArgs a)
        {
            if (sFailed) return;
            try
            {
                CASCompositorController style = CASCompositorController.Instance;
                bool open = style != null && style.Visible;
                if (open && (sPanel == null || sPanel.Disposed)) Create();
                if (sPanel != null && !sPanel.Disposed && sPanel.Visible != open) sPanel.Visible = open;
                Utilities.BlockScene(sPanel, false);
            }
            catch (Exception ex)
            {
                sFailed = true;         // warn once only, not every frame
                StyledNotification.Show(new StyledNotification.Format("Panel: " + ex, StyledNotification.NotificationStyle.kSystemMessage));
            }
        }

        static void Create()
        {
            WindowBase top = UIManager.GetUITopWindow();
            sLayout = UIManager.LoadLayoutAndAddToWindow(ResourceKey.CreateUILayoutKey("ExamplePanelLayout", 0), UICategory.CAS);   // tooltips and dialogs stay on top
            sPanel = top.GetChildByID(kPanel, true);
            if (sPanel == null) throw new Exception("layout not loaded");
            for (uint i = 0; i < 2; i++) GetButton(kTab + i).Click += OnTabClick;
            for (uint i = 0; i < 6; i++) GetButton(kFrame + i).Click += OnFrameClick;
            GetButton(kOk).Click += OnOkClick;
            Refresh();
            // the game preset window is 352 wide; Tiny UI Fix enlarges it, and we follow
            Utilities.Scale(sPanel, 412f, CASCompositorController.Instance.GetChildByID(0x15000, true), 352f);
        }

        static Button GetButton(uint id)
        {
            Button b = sPanel.GetChildByID(id, true) as Button;
            if (b == null) throw new Exception("missing button 0x" + id.ToString("X8"));
            return b;
        }

        static void Refresh()
        {
            for (int i = 0; i < 2; i++) GetButton(kTab + (uint)i).Selected = i == sTab;
            for (int i = 0; i < 6; i++) GetButton(kFrame + (uint)i).Selected = i == sFrame;
        }

        static void OnTabClick(WindowBase b, UIButtonClickEventArgs a) { sTab = (int)(b.ID - kTab); Refresh(); }
        static void OnFrameClick(WindowBase b, UIButtonClickEventArgs a) { sFrame = (int)(b.ID - kFrame); Refresh(); }
        static void OnOkClick(WindowBase b, UIButtonClickEventArgs a)
        {
            StyledNotification.Show(new StyledNotification.Format("Frame " + (sFrame + 1) + ", tab " + (sTab + 1), StyledNotification.NotificationStyle.kSystemMessage));
        }
    }
}
