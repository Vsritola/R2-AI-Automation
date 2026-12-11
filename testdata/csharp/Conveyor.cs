using System;
using System.Collections.Generic;

namespace Plant.Control
{
    [Serializable]
    [Description("Main line conveyor")]
    public partial class Conveyor : IDisposable
    {
        private const string TableName = "conveyor_state";
        public event EventHandler Started;

        public Conveyor(int id)
        {
            _id = id;
        }

        public string Name { get; set; } = "belt-1";

        public int Id
        {
            get { return _id; }
            set { _id = value; }
        }

        private int _id;

        public void Start()
        {
            Started?.Invoke(this, EventArgs.Empty);
        }

        public static T Clamp<T>(T value) where T : IComparable<T>
        {
            return value;
        }

        public void Dispose()
        {
        }

        public int this[int index]
        {
            get { return index + _id; }
        }

        public static Conveyor operator +(Conveyor a, Conveyor b)
        {
            return a;
        }

        ~Conveyor()
        {
        }

        #region Diagnostics
#if DEBUG
        public int Two() { return 2; }
#else
        public int Two() { return 20; }
#endif
        #endregion

        private class Nested { public void M() { } }
    }

    public struct Point
    {
        public int X;
        public int Get() { return X; }
    }

    public record Reading(int Id, double Value);

    public record struct Pair(int A, int B)
    {
        public int Sum() => A + B;
    }

    public interface IRunnable
    {
        void Run();
        void Idle() { }
    }

    public enum Mode { Auto, Manual }

    public delegate void Handler(int code);
}
