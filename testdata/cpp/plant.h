#pragma once
// plant.h -- a hand-written header for the C++ reader (P17-F); every name is invented.

#include <string>

namespace ns {

class Motor;

struct Reading {
    int value;
    double scaled;
};

class Motor : public Device {
public:
    Motor();
    ~Motor();
    void start(int speed);
    Motor* clone() const;
    operator int() const;
    template <class T> void put(T item);
    static int count;
    inline int id() const { return id_; }
    void copy(const Motor& other) = delete;
    Motor(const Motor& other) = default;
    virtual void stop() = 0;
private:
    int id_;
};

int helper(int x);

typedef int Speed;
using Name = std::string;

}  // namespace ns
