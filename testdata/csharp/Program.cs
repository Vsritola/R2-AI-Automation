using System;

var conn = "Server=plant-db;Database=control;";
Console.WriteLine(conn);
int Add(int a, int b) => a + b;
var twice = (int x) => x * 2;
Console.WriteLine(Add(1, twice(2)));

class Helper
{
    public static string Sql = "SELECT 1 FROM dual";
}
