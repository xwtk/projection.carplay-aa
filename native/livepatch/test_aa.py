"""Regression for `livepatch ... aa` (Android Auto 6.2) next to `recv` on every local build: either order gives the same
file, a second run passes through, and a damaged or half-patched library is refused.
usage: UNIVERSAL=<dir with tgt/<build>/system/lib/...> python3 -I test_aa.py <livepatch-host-binary>
The firmware corpus is not in this repository; the test is skipped when it is missing.
"""
import glob, os, subprocess, sys, tempfile

BIN = sys.argv[1]
TGT = os.path.join(os.environ.get("UNIVERSAL", os.path.expanduser("~/universal")), "tgt")
LIBS = sorted(glob.glob(os.path.join(TGT, "*/system/lib/libautoreceiver_infobank.so")))
if not LIBS:
    sys.exit("SKIP: no firmware corpus at " + TGT + " (set UNIVERSAL)")


def run(*a):
    return subprocess.run([BIN, *a], capture_output=True, text=True)


with tempfile.TemporaryDirectory() as td:
    def check(data, kind):
        p = os.path.join(td, "check.so")
        open(p, "wb").write(data)
        return run("check", p, kind).returncode

    def apply(data, kind):
        i, o = os.path.join(td, "in.so"), os.path.join(td, "out.so")
        open(i, "wb").write(data)
        r = run("apply", i, o, kind)
        assert r.returncode == 0, (kind, r.stdout + r.stderr)
        out = open(o, "rb").read()
        assert check(out, kind) == 10, (kind, "patched not already")
        return out

    for lib in LIBS:
        stock = open(lib, "rb").read()
        sites = {l.split()[1]: int(l.split()[2], 16) for l in run("locate", lib, "aa").stdout.splitlines()}
        assert len(sites) == 6, (lib, sites)
        minor = sites["request"] + 2
        aa, recv = apply(stock, "aa"), apply(stock, "recv")
        assert len(aa) == len(stock), (lib, "aa changed the size")
        assert recv[minor] == 7 and aa[minor] == 4, (lib, "the minor number")
        assert apply(aa, "recv") == apply(recv, "aa"), (lib, "the order matters")
        # the receiver patch up to Turn-by-Turn 1.4.9 made it 1.6
        old = bytearray(recv)
        old[minor] = 6
        assert len(apply(bytes(old), "aa")) == len(recv), (lib, "on 1.6")
        # another package's newer version stays
        new = bytearray(stock)
        new[minor - 2], new[minor] = 6, 2
        assert apply(bytes(new), "recv")[minor - 2:minor + 2] == bytes(new[minor - 2:minor + 2]), (lib, "lowered")
        for name, at in sites.items():
            for data in (stock, aa):
                bad = bytearray(data)
                bad[at] ^= 0x40
                assert check(bytes(bad), "aa") == 1, (lib, name, "damage accepted")
            half = bytearray(stock)
            half[at:at + 16] = aa[at:at + 16]
            assert check(bytes(half), "aa") == 1, (lib, name, "half a patch accepted")

print("aa regression ok:", len(LIBS), "libraries")
