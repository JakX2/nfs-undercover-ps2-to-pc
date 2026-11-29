#!/usr/bin/env python3
"""Native original-free SI packet admission fixture on Windows and Linux."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'test_si_transfer_arguments_v981.cpp'
MARKERS = (
    b'V1040_ARGUMENT_ABI exact=4 tail_only=12 core_refused=1008 invalid_proof_refused=96 original_execution=0',
    b'V1037_QUEUE_HISTORY channels=4 register_only=4 consumed=4 restored=4 read_only=1 original_execution=0',
    b'V981_TRANSFER_ARGUMENTS valid=4 refused=12 read_only=1 original_execution=0',
)

class QueueAbiCompiled(unittest.TestCase):
    def test_native_packet_and_malformed_metadata(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            if os.name == 'nt':
                cmake = shutil.which('cmake')
                self.assertIsNotNone(cmake, 'CMake required for native Windows ABI tests')
                (root / 'CMakeLists.txt').write_text(
                    'cmake_minimum_required(VERSION 3.20)\n'
                    'project(QueueAbi LANGUAGES CXX)\n'
                    'add_executable(queue_abi "' + SOURCE.as_posix() + '")\n'
                    'target_compile_features(queue_abi PRIVATE cxx_std_20)\n'
                    'target_include_directories(queue_abi PRIVATE "' + HERE.as_posix() + '")\n'
                    'target_compile_options(queue_abi PRIVATE /W4 /WX /utf-8 /Zc:__cplusplus)\n',
                    encoding='utf-8',
                )
                commands = (
                    [cmake, '-S', str(root), '-B', str(root / 'build'),
                     '-G', 'Visual Studio 17 2022', '-A', 'x64'],
                    [cmake, '--build', str(root / 'build'), '--config', 'Release', '--parallel', '2'],
                )
                exe = root / 'build/Release/queue_abi.exe'
            else:
                gxx = shutil.which('g++')
                self.assertIsNotNone(gxx, 'G++ required for native Linux ABI tests')
                exe = root / 'queue_abi'
                commands = ([
                    gxx, '-std=c++20', '-O1', '-Wall', '-Wextra', '-Werror',
                    '-fsanitize=address,undefined', '-fno-pie', '-no-pie',
                    '-I' + str(HERE), str(SOURCE), '-o', str(exe)
                ],)
            for args in commands:
                done = subprocess.run(args, capture_output=True, timeout=180)
                self.assertEqual(done.returncode, 0,
                                 (done.stdout + done.stderr).decode(errors='replace'))
            env = dict(os.environ)
            if os.name != 'nt':
                env.setdefault('ASAN_OPTIONS', 'detect_leaks=0')
            run = subprocess.run([str(exe)], capture_output=True, timeout=30, env=env)
            self.assertEqual(run.returncode, 0,
                             (run.stdout + run.stderr).decode(errors='replace'))
            self.assertEqual(run.stderr, b'')
            self.assertEqual(tuple(run.stdout.splitlines()), MARKERS)

if __name__ == '__main__':
    unittest.main()
