namespace Plant.Control;

using System;

public partial class Conveyor
{
    public void Log(int id)
    {
        string a = "SELECT state FROM conveyor_state WHERE id = 1";
        string b = @"SELECT *
FROM conveyor_log";
        string c = $"UPDATE conveyor_state SET state = {id}";
        string d = $@"DELETE FROM {TableName} WHERE id = {id}";
        string e = """
            INSERT INTO conveyor_log (msg) VALUES ('started')
            """;
        string f = $"""
            SELECT {id} FROM conveyor_log
            """;
        char g = 'x';
        Func<int, string> h = i => $"row {i}";
        Action k = delegate { Console.WriteLine(a); };
        static int Twice(int q) => q * 2;
        int Local(int q) { return q + Twice(q); }
        Console.WriteLine(b + c + d + e + f + g + h(1) + Local(id));
        k();
        this.Start();
        Conveyor.Clamp<int>(3);
    }

    public void Log(string s) { }

    public void Reset() { }

    public void reset() { }

    static Conveyor() { }
}
