// Runs on Windows, without the game. validate.py compiles it, runs it and requires "clicks: N" with N >= 10000.
using System;
using Example.Panel;

static class Test
{
    static void Check(bool ok, string what) { if (!ok) { Console.WriteLine("FAILED: " + what); Environment.Exit(1); } }

    static void Main()
    {
        // The cases a player does on purpose
        Choice e = new Choice();
        Check(!e.Undo(), "undo with nothing done is refused");
        Check(e.Change(1, 3) && e.Tab == 1 && e.Item == 3, "change");
        Check(!e.Change(1, 3), "picking the same adds no step");
        Check(e.Undo() && e.Tab == 0 && e.Item == 0, "undo goes back to what it was");

        // A monkey clicking everything, including what does not exist
        Random r = new Random(7);
        const int kClicks = 20000;
        for (int i = 0; i < kClicks; i++)
        {
            int tab = e.Tab, item = e.Item;
            if (r.Next(3) == 0) e.Undo();
            else if (e.Change(r.Next(-1, 4), r.Next(-1, 9)))
            {
                int a = e.Tab, b = e.Item;
                Check(e.Undo() && e.Tab == tab && e.Item == item, "every step can be undone, click " + i);
                e.Change(a, b);
            }
            Check(e.Tab >= 0 && e.Tab < Choice.kTabs && e.Item >= 0 && e.Item < Choice.kItems, "the choice always exists, click " + i);
        }
        Console.WriteLine("clicks: " + kClicks);
    }
}
