int guest(int);
int core(int value) { return guest(value) + 2; }
