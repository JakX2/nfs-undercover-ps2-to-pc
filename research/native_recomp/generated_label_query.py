"""Bounded, ephemeral candidate queries for generated C++ label audits.

Only narrow the search; callers must retain exact body/word/ownership and
cardinality validation. No source or guest addresses are printed or stored.
"""
import re


class GeneratedLabelQuery:
    def __init__(self, addresses):
        roots = tuple(addresses)
        if (not 1 <= len(roots) <= 64 or
                any(type(pc) is not int or not 0 <= pc <= 0xffffffff
                    for pc in roots) or len(set(roots)) != len(roots)):
            raise ValueError('generated label query geometry')
        alternatives = '|'.join(f'{pc:x}' for pc in sorted(roots))
        self._canonical = re.compile(r'(?mi)^loc_(' + alternatives + r'): ;$')
        # Numeric body audits accept leading zeroes, and a sliced body
        # may start immediately after the declaration's opening brace.
        # Deliberately omit the line-start anchor in this broad filter.
        self._numeric = re.compile(r'loc_0*(?:' + alternatives + r'): ;', re.I)

    def present(self, source):
        """Equivalent to per-address canonical multiline re.search."""
        return {int(m[1], 16) for m in self._canonical.finditer(source)}

    def may_contain_numeric(self, source):
        """False only when no legacy numeric label can exist in the body."""
        return self._numeric.search(source) is not None
