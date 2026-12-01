"""eTutti Slim (R13SL rule): builds and runs the PC tests of power_logic.h with the MinGW g++ of the Pico toolchain.  Shows ALL output; exit code != 0 on a build error or a failed test.

    python etutti/firmware/slim/test/run_host_tests.py
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GPP = "C:/Users/julia/pico/mingw/mingw64/bin/g++.exe"


def main():
    exe = os.path.join(HERE, "host_test_power.exe")
    if os.path.exists(exe):
        os.remove(exe)
    r = subprocess.run([GPP, "-std=c++17", "-O2", "-Wall", "-Wextra", os.path.join(HERE, "host_test_power.cpp"), "-o", exe])
    if r.returncode != 0 or not os.path.exists(exe):
        print("ERRO: a compilacao falhou (codigo %d)" % r.returncode)
        return 2
    r = subprocess.run([exe])
    print("--- codigo de saida dos testes: %d | %s | %s" % (r.returncode, "host_test_power.exe", time.strftime("%Y-%m-%d %H:%M:%S")))
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
