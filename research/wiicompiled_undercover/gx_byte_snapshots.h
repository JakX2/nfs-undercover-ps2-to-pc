#pragma once
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <memory>
#include <new>
#include <unordered_map>
#include "gx_exact_equal.h"
#ifdef UC_GX_WRITE_WATCH
#include "gx_write_watch.h"
#endif

// Exact byte identity, bounded payload storage, no eviction of unrelated keys.
// A missing snapshot must use the caller's original content hash path.
class UcByteSnapshots {
    struct Entry {
        std::unique_ptr<uint8_t[]> bytes; size_t size;
#ifdef UC_GX_WRITE_WATCH
        UcGxWriteWatch::Token token{};
#endif
    };
    std::unordered_map<uint32_t, Entry> entries;
    size_t limit, used = 0;
public:
    enum class Match { missing, same, different };
    explicit UcByteSnapshots(size_t budget) : limit(budget) {}
    size_t resident() const { return used; }
    Match compare(uint32_t key, const uint8_t* src, size_t size) const {
        auto it = entries.find(key);
        if (it == entries.end()) return Match::missing;
        bool same = false;
        if (it->second.size == size) {
#ifdef UC_GX_WRITE_WATCH
            same = uc_gx_write_watch().compare(it->second.token,src,size,it->second.bytes.get());
#else
            same = uc_exact::equal(it->second.bytes.get(),src,size);
#endif
        }
        return same ? Match::same : Match::different;
    }
    bool save(uint32_t key, const uint8_t* src, size_t size) {
        auto it = entries.find(key);
        if (it != entries.end()) {
            if (size == it->second.size) {
#ifdef UC_GX_WRITE_WATCH
                it->second.token=uc_gx_write_watch().save(src,size);
#endif
                std::memcpy(it->second.bytes.get(), src, size);
                return true;
            }
            used -= it->second.size;
            entries.erase(it); // discard stale identity even if replacement fails
        }
        if (!size || size > limit - used) return false;
        std::unique_ptr<uint8_t[]> bytes(new (std::nothrow) uint8_t[size]);
        if (!bytes) return false;
        Entry entry{std::move(bytes), size};
#ifdef UC_GX_WRITE_WATCH
        entry.token=uc_gx_write_watch().save(src,size);
#endif
        std::memcpy(entry.bytes.get(), src, size);
        entries.emplace(key, std::move(entry));
        used += size;
        return true;
    }
};
