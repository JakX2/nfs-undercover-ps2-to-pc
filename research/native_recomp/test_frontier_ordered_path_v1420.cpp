// Synthetic-only native executable. No game inputs or original addresses.
#include "wii_frontier_ordered_path_v1420.h"
#include <array>
#include <cstdint>
#include <iostream>
#include <span>
#include <stdexcept>
using namespace undercover::wii;

constexpr std::uint32_t Root=0x80004000u;
constexpr std::array<CallbackFrontierWord,5> labels{{
    {Root,0x60000000u},{Root+4u,0x60000000u},
    {Root+8u,0x60000000u},{Root+12u,0x60000000u},
    {Root+16u,0x48000001u}
}};

static void need(bool cond) {
    if (!cond) throw std::runtime_error("path invariant");
}
template<std::size_t N>
static BoundedOrderedFrontierPath path(const std::array<unsigned,N>& order) {
    BoundedOrderedFrontierPath out;
    for (auto index:order) need(out.observe(labels.at(index).pc,labels));
    need(out.valid() && out.visits()==N);
    return out;
}
int main() {
    // Two control flows have equal visits and identical terminal label,
    // yet different intermediate labels. Both must remain distinguishable.
    const std::array<unsigned,4> first{{0u,1u,2u,4u}};
    const std::array<unsigned,4> alternate{{0u,1u,3u,4u}};
    const auto a=path(first);
    const auto b=path(alternate);
    const auto replica=path(first);
    need(a.visits()==b.visits() && a.ordinals().back()==b.ordinals().back());
    need(a.same_path(replica) && a.digest()==replica.digest());
    need(!a.same_path(b) && a.digest()!=b.digest());
    auto one=a;
    need(!one.observe(Root+88u,labels) && !one.valid());
    need(!one.same_path(a));
    need(!one.observe(labels[0].pc,labels)); // sticky refusal
    auto unsorted=labels;
    unsorted[2].pc=unsorted[1].pc;
    BoundedOrderedFrontierPath duplicated;
    need(!duplicated.observe(labels[0].pc,unsorted) && !duplicated.valid());
    BoundedOrderedFrontierPath bounded;
    for (unsigned i=0; i<BoundedOrderedFrontierPath::Capacity; ++i)
        need(bounded.observe(labels[0].pc,labels));
    need(bounded.visits()==BoundedOrderedFrontierPath::Capacity);
    need(!bounded.observe(labels[0].pc,labels));
    std::cout << "FRONTIER_ORDERED_PATH synthetic=1 "
                 "equal_count_distinct_path=1 repeated_path_equal=1 "
                 "unmapped_refused=1 ambiguous_table_refused=1 "
                 "overflow_refused=1 original_execution=0\n";
    return 0;
}
