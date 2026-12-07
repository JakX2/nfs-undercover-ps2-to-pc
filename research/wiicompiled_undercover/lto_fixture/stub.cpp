int core(int);
int platform(int value) { return core(value) - 1; }
