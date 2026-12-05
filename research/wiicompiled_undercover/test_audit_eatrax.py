import pathlib
import struct
import tempfile
import unittest
from unittest.mock import patch
from audit_eatrax import records, symbol_candidates, audit_attributes


def fixture():
    data = bytearray(b'\0'*4096)
    cursor = 0
    ptr = 4096
    for n in range(1,31):
        start = 2048+(n-1)*36
        struct.pack_into('>9I',data,start,1,0,2,0,3,0,0x1000000+n,3,1+(n-1)%3)
        labels = ('CD','ARTIST','SONG') if n==30 else ('SONG','ARTIST','CD')
        for k,label in enumerate(labels):
            name = f'MUSIC_{label}_{n}\0'.encode()
            data[cursor:cursor+len(name)] = name
            data.extend(struct.pack('>III',start+4+8*k,0x30001,cursor))
            cursor+=len(name)
    return data,ptr


class TestAudit(unittest.TestCase):
    def test_records(self):
        d,p = fixture()
        rows = records(d,0,2048,p,len(d))
        self.assertEqual(len(rows),30)
        self.assertEqual(rows[-1][-1],'CD/ARTIST/SONG')
        self.assertEqual(rows[1][4],2)

    def test_reject(self):
        for offset,value in [(2048+32,0),(2048+4,1),(4096+8,99999),(4096,0xffffffff)]:
            d,p = fixture()
            struct.pack_into('>I',d,offset,value)
            with self.assertRaises(ValueError):
                records(d,0,2048,p,len(d))
        with self.assertRaises(ValueError): audit_attributes(b'VPAK')

    def test_symbols(self):
        dol=bytearray(272)
        struct.pack_into('>I',dol,0,256)
        struct.pack_into('>I',dol,0x48,0x80004000)
        struct.pack_into('>I',dol,0x90,16)
        import hashlib
        with tempfile.TemporaryDirectory() as root:
            path=pathlib.Path(root)/'symbols.tsv'
            path.write_text('addr\tsize\ttype\tname\tdemangled\n80004000\t8\t2\tGetEATraxClassFilter\tGetEATraxClassFilter()\n80004008\t8\t2\tUnrelated\tUnrelated()\n80004010\t4\t2\tMusicOutside\tMusicOutside()\n')
            with patch('audit_eatrax.DOL_SHA',hashlib.sha256(dol).hexdigest()):
                result=list(symbol_candidates(path,dol))
            self.assertEqual(len(result),1)
            self.assertTrue(result[0].endswith('GetEATraxClassFilter()'))


if __name__ == '__main__':
    unittest.main()
