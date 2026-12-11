// plant.cpp -- a hand-written module for the C++ reader (P17-F); every name is invented.
#include "plant.h"

namespace ns {

Motor::Motor() : id_(0) {
    helper(id_);
}

Motor::~Motor() {
    this->stop();
}

Motor::operator int() const {
    return id_;
}

std::ostream& operator<<(std::ostream& out, const Motor& m) {
    return out << m.id();
}

Motor* Motor::clone() const {
    Motor* p = new Motor();
    p->stop();
    return p;
}

template <class T>
class Box {
public:
    void put(T item);
    T take() { return item_; }
private:
    T item_;
};

template <class T>
void Box<T>::put(T item) {
    item_ = item;
}

template <>
void Box<int>::put(int item) {
    item_ = make<int>() + item;
}

}  // namespace ns

namespace a::b {
int f() {
    return ns::helper(1);
}
}  // namespace a::b

namespace {
int hidden() {
    return a::b::f();
}
}  // namespace

extern "C" {
int c_entry(int x) {
    return x + hidden();
}
}

#ifdef PLANT_FAST
int speed() { return 1; }
#else
int speed() { return 2; }
#endif

int Run() {
    ns::Motor* obj = new ns::Motor();
    obj->start(1);
    return 0;
}

int run() {
    ns::Reading obj;
    obj.value = Run();
    return obj.value;
}
