// Ready-made snippets to copy. Change the namespace.
// Scale and BlockScene come from a mod that has run in the game; Catalog and Photograph compile, but confirm in yours.
using System;
using System.Collections.Generic;
using System.Xml;
using Sims3.SimIFace;
using Sims3.SimIFace.CAS;
using Sims3.UI;
using Sims3.UI.CAS;

namespace Example.Panel
{
    public static class Utilities
    {
        // ---- Remember in the save that the player hid the panel. A string survives version changes ----
        [PersistableStatic]
        static string sSaved;
        public static bool Hidden { get { return sSaved == "hidden"; } set { sSaved = value ? "hidden" : ""; } }

        // ---- Enlarged UI (Tiny UI Fix): call once, on creation ----
        // neighbor: original window open alongside; neighborWidth: its width in the game layout; width: yours, in your layout
        public static void Scale(WindowBase panel, float width, WindowBase neighbor, float neighborWidth)
        {
            if (neighbor == null) return;
            Rect a = neighbor.Area, p = panel.Area;
            float ratio = (a.BottomRight.x - a.TopLeft.x) / neighborWidth / ((p.BottomRight.x - p.TopLeft.x) / width);
            if (ratio < 0.5f || ratio > 4f || Math.Abs(ratio - 1f) < 0.02f) return;   // already enlarged, or odd measure
            Apply(panel, ratio);
        }

        static void Apply(WindowBase window, float ratio)
        {
            Rect a = window.Area;
            window.Area = new Rect(Round(a.TopLeft.x * ratio), Round(a.TopLeft.y * ratio), Round(a.BottomRight.x * ratio), Round(a.BottomRight.y * ratio));
            Button button = window as Button;
            MultiDrawable drawing = button == null ? null : button.Drawable as MultiDrawable;
            IconDrawable icon = drawing == null ? null : drawing[1] as IconDrawable;
            if (icon != null) icon.Scale *= ratio;
            WindowBase child;
            for (uint i = 0; (child = window.GetChildByIndex(i)) != null; i++) Apply(child, ratio);
        }

        static float Round(float v) { return (float)Math.Round(v); }

        // ---- A click on the panel must not pass through to the scene: call every frame (Tick) ----
        static bool sBlocking;
        public static void BlockScene(WindowBase panel, bool draggingColor)
        {
            bool over = false;
            if (panel != null && !panel.Disposed && panel.Visible && !draggingColor)
            {
                Vector2 p = panel.ScreenToWindow(UIManager.GetCursorPosition());
                Rect a = panel.Area;
                const float kMargin = 12f;   // protects before the cursor reaches the edge
                over = p.x >= -kMargin && p.y >= -kMargin && p.x <= a.BottomRight.x - a.TopLeft.x + kMargin && p.y <= a.BottomRight.y - a.TopLeft.y + kMargin;
            }
            if (over == sBlocking) return;
            WindowBase scene = UIManager.GetSceneWindow();
            if (scene == null) return;
            scene.IgnoreMouse = over;
            sBlocking = over;
        }

        // ---- Content from other modders: every XML of your group, in any package ----
        public static List<XmlElement> Catalog(uint group, string element)
        {
            List<XmlElement> items = new List<XmlElement>();
            foreach (ResourceKey key in new KeySearch(0x0333406C))
            {
                if (key.GroupId != group) continue;
                try
                {
                    XmlDocument doc = Simulator.LoadFromResourceKey(key);
                    foreach (XmlNode node in doc.GetElementsByTagName(element)) items.Add((XmlElement)node);
                }
                catch (Exception) { }        // one bad XML must not take down the others
            }
            return items;
        }

        // ---- Photo of a game object in a mini() window ----
        public static void Photograph(WindowBase mini, string model)
        {
            Window window = mini as Window;
            ImageDrawable picture = window == null ? null : window.Drawable as ImageDrawable;
            if (picture == null) return;
            picture.Image = UIManager.GetThumbnailImage(new ThumbnailKey(UIUtils.GetModelResourceKey(model), ThumbnailSize.Medium));
            mini.Invalidate();
        }
    }
}
