#pragma once
#include <cstddef>
#include <cstdint>
#include <vector>

// A reset of any watched range must preserve dirtiness for overlapping snapshots.
class UcWriteWatchEpochs {
    std::vector<uint64_t> pages;
    uint64_t epoch = 0;
public:
    explicit UcWriteWatchEpochs(size_t count) : pages(count, 0) {}
    uint64_t now() const { return epoch; }
    bool mark(size_t page) {
        if (page >= pages.size() || epoch == UINT64_MAX) return false;
        pages[page] = ++epoch;
        return true;
    }
    bool clean(size_t first, size_t count, uint64_t since) const {
        if (!count || first >= pages.size() || count > pages.size() - first || since > epoch) return false;
        for (size_t i = first; i < first + count; ++i)
            if (pages[i] > since) return false;
        return true;
    }
};
