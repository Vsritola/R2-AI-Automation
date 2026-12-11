DEFINE_TABLE()
BEGIN_MAP(Conveyor)
END_MAP()

class EXPORT_API Motor {
    void spin() {}
};

DECLARE_THING(Foo) {
public:
    void m();
};

class Belt {
public:
    virtual int CALLCONV Plain(int width);
    int width() const { return width_; }
private:
    int width_;
};

int Belt::Plain(int width) {
    return width;
}

// macros.cpp -- hand-written; every macro name above is invented (see README.md).
