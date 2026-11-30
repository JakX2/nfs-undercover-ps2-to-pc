#!/usr/bin/env python3
"""Compile and run the original-free ordered-path C++ helper on this host."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

HERE=Path(__file__).resolve().parent
EXPECTED=(b"FRONTIER_ORDERED_PATH synthetic=1 "
          b"equal_count_distinct_path=1 repeated_path_equal=1 "
          b"unmapped_refused=1 ambiguous_table_refused=1 "
          b"overflow_refused=1 original_execution=0")


class OrderedFrontierSource(unittest.TestCase):
    def test_build_and_run_native_original_free_ordered_path(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            cmake=root/'CMakeLists.txt'
            cmake.write_text(
                'cmake_minimum_required(VERSION 3.20)\n'
                'project(OrderedFrontierPath LANGUAGES CXX)\n'
                'set(CMAKE_CXX_STANDARD 20)\n'
                'set(CMAKE_CXX_STANDARD_REQUIRED ON)\n'
                f'add_executable(frontier_path "{(HERE/"test_frontier_ordered_path_v1420.cpp").as_posix()}")\n'
                f'target_include_directories(frontier_path PRIVATE "{HERE.as_posix()}")\n'
                f'add_executable(frontier_witness_path "{(HERE/"test_callback_frontier_ordered_path_v1420.cpp").as_posix()}")\n'
                f'target_include_directories(frontier_witness_path PRIVATE "{HERE.as_posix()}")\n'
                'if(MSVC)\n'
                '  target_compile_options(frontier_path PRIVATE /W4 /WX /utf-8 /Zc:__cplusplus)\n'
                '  target_compile_options(frontier_witness_path PRIVATE /W4 /WX /utf-8 /Zc:__cplusplus)\n'
                'else()\n'
                '  target_compile_options(frontier_path PRIVATE -Wall -Wextra -Werror)\n'
                '  target_compile_options(frontier_witness_path PRIVATE -Wall -Wextra -Werror)\n'
                'endif()\n', encoding='utf-8')
            args=['cmake','-S',str(root),'-B',str(root/'build')]
            if os.name=='nt':
                args+=['-G','Visual Studio 17 2022','-A','x64']
            proc=subprocess.run(args,capture_output=True,timeout=90)
            self.assertEqual(proc.returncode,0,(proc.stdout+proc.stderr)[-3000:])
            proc=subprocess.run(
                ['cmake','--build',str(root/'build'),'--config','Release','--parallel','2'],
                capture_output=True,timeout=180)
            self.assertEqual(proc.returncode,0,(proc.stdout+proc.stderr)[-3000:])
            exe=root/'build'/('Release/frontier_path.exe' if os.name=='nt' else 'frontier_path')
            proc=subprocess.run([exe],capture_output=True,timeout=15)
            self.assertEqual(proc.returncode,0,(proc.stdout+proc.stderr)[-3000:])
            self.assertEqual(proc.stdout.strip(),EXPECTED)
            self.assertEqual(proc.stderr,b'')
            witness=(root/'build'/
                     ('Release/frontier_witness_path.exe' if os.name=='nt'
                      else 'frontier_witness_path'))
            proc=subprocess.run([witness],capture_output=True,timeout=15)
            self.assertEqual(proc.returncode,0,(proc.stdout+proc.stderr)[-3000:])
            self.assertEqual(proc.stdout.strip(),
                             b"FRONTIER_WITNESS_PATH synthetic=1 "
                             b"valid_23_visits=2 stores=3 ordinal=3 "
                             b"different_23_paths=1 repeated_path_equal=1 "
                             b"original_execution=0")
            self.assertEqual(proc.stderr,b'')


if __name__=='__main__':
    unittest.main()
