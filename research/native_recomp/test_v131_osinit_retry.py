#!/usr/bin/env python3
"""Original-free conditional PPC branch decoder and OSInit retry tests."""
import unittest
from pathlib import Path
from diagnose_v131_osinit_retry import CALL,CONDITION,EXPECTED_CALLEE,EXPECTED_EXIT_CALLEE,branch16_dest,analyze,report
HERE=Path(__file__).resolve().parent

class V131Decode(unittest.TestCase):
    @staticmethod
    def original_free_window():
        rel=(EXPECTED_CALLEE-CALL)&0x03fffffc
        first=(18<<26)|rel|1
        compare=(10<<26)|(3<<16)|1
        retry_disp=(CALL-CONDITION)&0xffff
        conditional=(16<<26)|(12<<21)|(2<<16)|(retry_disp&0xfffc)
        final=(18<<26)|(((EXPECTED_EXIT_CALLEE-(CALL+12))&0x03fffffc))|1
        return (first,compare,conditional,final)
    def test_signed_relative_branch(self):
        negative=(16<<26)|(12<<21)|(2<<16)|(0xfff8&0xfffc)
        self.assertEqual(branch16_dest(negative,CONDITION),CONDITION-8)
        with self.assertRaises(ValueError):
            branch16_dest(0x48000001,CONDITION)
    def test_loop_compare_and_branch_without_owner_words(self):
        d=analyze(self.original_free_window())
        self.assertEqual(d["cmp_reg"],3)
        self.assertEqual(d["compare_imm"],1)
        self.assertEqual(d["compare_zero"],0)
        self.assertEqual(d["retry_back"],1)
        self.assertEqual(d["retry_on_equal"],1)
        self.assertEqual(d["next_call"],EXPECTED_EXIT_CALLEE)
        self.assertIn("V131_OSINIT_RETRY cmp_reg=3",report(d))
    def test_mutated_retry_contract_rejected(self):
        base=self.original_free_window()
        mutants={
            "compare_zero":(1,base[1]&~0xffff),
            "compare_two":(1,(base[1]&~0xffff)|2),
            "compare_r4":(1,(base[1]&~(31<<16))|(4<<16)),
            "compare_cr1":(1,base[1]|(1<<23)),
            "compare_reserved":(1,base[1]|(1<<21)),
            "wrong_condition":(2,(base[2]&~(31<<21))|(4<<21)),
            "wrong_cr_bit":(2,(base[2]&~(31<<16))|(1<<16)),
            "wrong_branch_target":(2,base[2]+4),
            "absolute_branch":(2,base[2]|2),
            "linked_branch":(2,base[2]|1),
            "wrong_helper":(0,base[0]+4),
            "wrong_exit":(3,base[3]+4),
        }
        for name,(index,new_word) in mutants.items():
            with self.subTest(name=name):
                words=list(base)
                words[index]=new_word
                with self.assertRaises(ValueError):
                    analyze(tuple(words))
    def test_private_authentication_and_no_opcode_dump(self):
        s=(HERE/"diagnose_v131_osinit_retry.py").read_text()
        self.assertIn("hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA",s)
        self.assertNotIn("print(words)",s)
        self.assertNotIn("print(raw)",s)
        self.assertIn("V131_OSINIT_RETRY result=failed",s)
if __name__=="__main__":
    unittest.main()
