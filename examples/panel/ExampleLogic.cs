// The panel rules, with no UI at all: that is why they run and are tested outside the game.
// The panel script only calls these methods and then draws what is in Tab, Item and CanUndo.
using System.Collections.Generic;

namespace Example.Panel
{
    public class Choice
    {
        public const int kTabs = 2, kItems = 6, kSteps = 50;
        readonly List<int[]> mHistory = new List<int[]>();
        public int Tab, Item;

        public bool CanUndo { get { return mHistory.Count > 0; } }

        // Returns false when the action was refused: the UI shakes and plays ui_error
        public bool Change(int tab, int item)
        {
            if (tab < 0 || tab >= kTabs || item < 0 || item >= kItems || tab == Tab && item == Item) return false;
            mHistory.Add(new int[] { Tab, Item });
            if (mHistory.Count > kSteps) mHistory.RemoveAt(0);
            Tab = tab; Item = item;
            return true;
        }

        public bool Undo()
        {
            if (!CanUndo) return false;
            int[] v = mHistory[mHistory.Count - 1];
            mHistory.RemoveAt(mHistory.Count - 1);
            Tab = v[0]; Item = v[1];
            return true;
        }
    }
}
