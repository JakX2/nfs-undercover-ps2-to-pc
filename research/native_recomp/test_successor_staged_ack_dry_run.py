"""Nested V1460-V1462 staging without original inputs.

Keep every wrapper preflight/validator from V1430 onward. Mock only
original-dependent leaf geometry/installation and earlier V1422 route.
The staged epilogue witness must be absent before V1152 and exact after.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import ExitStack
from unittest.mock import patch
import unittest

import prepare_windows_success_handler_return_v1430 as handler
import prepare_windows_success_rfi_v1440 as rfi
import prepare_windows_success_dispatch_v1450 as dispatch
import prepare_windows_success_ack_v1460 as ack
import prepare_windows_success_ack_helper_v1461 as helper
import prepare_windows_success_ack_callback_v1462 as callback

HERE=Path(__file__).resolve().parent
HEADERS=(
    'v850_private_callback_return.h','v868_private_handler_suffix.h',
    'v919_private_handler_epilogue.h','v920_private_handler_resume.h',
    'wii_callback_return_v846.h','wii_handler_suffix_guard_v868.h',
    'wii_handler_index_branch_v911.h','v922_private_irq_return.h',
    'v939_private_second_vector.h','v663_private_external_expectations.h',
    'wii_second_si_dispatch_v944.h','wii_pending_external_reentry_v932.h',
    'v667_private_si_dispatch_expectations.h','wii_si_dispatch_v667.h',
    'wii_irq_return_witness_v482.h','wii_second_completion_ack_v950.h',
    'wii_bounded_ack_call_route_v956.h','wii_callback_identity_v796.h',
)


class StagedAckDryRun(unittest.TestCase):
    def simulate(self,version,fault=None):
        self.events=[]
        with TemporaryDirectory() as td:
            root=Path(td)
            dest=root/'nWiiRuntime/include/undercover'
            dest.mkdir(parents=True)
            for name in HEADERS:(dest/name).write_text('#pragma once\n')
            private=dest/'v958_private_second_ack.h'
            staged=dest/ack.EPILOGUE_WITNESS
            if fault=='preexisting':staged.write_bytes(b'old')
            def append(name,mode):
                def run(dol,elf,out,host):
                    self.events.append(name)
                    private.write_text(private.read_text()+mode)
                return run
            def suffix(*args):
                self.events.append('V1422')
                private.write_text(''.join(handler.BASE))
            def epilogue(dol,elf,out,host):
                self.events.append('V1152')
                self.assertFalse(staged.exists())
                if fault!='missing':
                    staged.write_bytes(b'wrong' if fault=='wrong' else
                                       (host/ack.EPILOGUE_WITNESS).read_bytes())
                private.write_text(private.read_text()+rfi.RFI_MODE)
            def install_ack(*args):
                self.events.append('V1169')
                self.assertEqual(staged.read_bytes(),(HERE/ack.EPILOGUE_WITNESS).read_bytes())
                private.write_text(private.read_text()+ack.ACK_MODE)
            def install_helper(*args,callback=False):
                self.events.append('V1176-callback' if callback else 'V1176')
                self.assertEqual(callback,version==1462)
                self.assertEqual(staged.read_bytes(),(HERE/ack.EPILOGUE_WITNESS).read_bytes())
                private.write_text(private.read_text()+helper.HELPER_MODE+
                                   (globals()['callback'].CALLBACK_MODE if callback else ''))
                if callback:
                    (dest/'v1175_private_ack_helper.h').write_text(
                        'HeldAckCallbackExpectation callback_expected{test};\n'
                        'callback_words=v958::success_callback_words;\n'
                        'callback_sites=v958::success_callback_sites;\n')
            with ExitStack() as stack:
                for module, name, fn in (
                    (handler,'preflight_suffix',lambda *args:None),
                    (handler,'install_suffix',suffix),
                    (handler,'install_return',append('V1134',handler.RETURN_MODE)),
                    (handler,'install_handler',append('V1141',handler.HANDLER_MODE)),
                    (handler,'install_handler_return',append('V1146',handler.HANDLER_RETURN_MODE)),
                    (rfi,'install_epilogue',epilogue),
                    (dispatch,'install_dispatch',append('V1161',dispatch.DISPATCH_MODE)),
                    (ack,'install_ack',install_ack),
                    (helper,'install_helper',install_helper),
                    (callback,'install_helper',install_helper),
                ):
                    stack.enter_context(patch.object(module,name,side_effect=fn))
                {1460:ack,1461:helper,1462:callback}[version].install(b'',b'',root,HERE)
            return self.events

    def test_all_three_routes_create_witness_at_epilogue(self):
        prefix=['V1422','V1134','V1141','V1146','V1152','V1161','V1169']
        for version,extra in ((1460,[]),(1461,['V1176']),(1462,['V1176-callback'])):
            with self.subTest(version=version):
                self.assertEqual(self.simulate(version),prefix+extra)

    def test_preexisting_witness_refused_before_any_installer(self):
        for version in (1460,1461,1462):
            with self.subTest(version=version),self.assertRaisesRegex(
                    ValueError,'Windows V1460 ACK predecessor'):
                self.simulate(version,'preexisting')
            self.assertEqual(self.events,[])

    def test_missing_or_changed_created_witness_refused_before_ack(self):
        for version in (1460,1461,1462):
            for fault in ('missing','wrong'):
                with self.subTest(version=version,fault=fault),self.assertRaisesRegex(
                        ValueError,'Windows V1460 ACK predecessor'):
                    self.simulate(version,fault)
                self.assertEqual(self.events,['V1422','V1134','V1141','V1146','V1152','V1161'])


if __name__=='__main__':
    unittest.main()
