import datetime as dt

import pytest

from proploop import cli, idle, locks

LAUNCHD_IDLE = "PID\tStatus\tLabel\n-\t0\tse.skylink.nightly\n3843\t0\tse.martin-board\n"
LAUNCHD_BUSY = "PID\tStatus\tLabel\n4242\t0\tse.skylink.nightly\n3843\t0\tse.martin-board\n"
PS_IDLE = "  1 0.0 /sbin/launchd\n 99 0.1 /opt/homebrew/bin/ollama serve\n"
PS_RESCUE = "  77 92.2 cp -p /Users/x/.colima/_lima/_disks/colima/datadisk datadisk.copy\n"
PS_SKY = " 500 55.0 python /Users/x/Code/skylink-station/run.py\n"


class FakeProbe(idle.Probe):
    def __init__(self, launchd=LAUNCHD_IDLE, ps=PS_IDLE, load=(1.0, 8), swap="total = 0.00M  used = 0.00M  free = 0.00M",
                 mem="System-wide memory free percentage: 60%", heartbeat=False, now=dt.datetime(2026, 11, 30, 10, 0)):
        self._a = dict(launchd=launchd, ps=ps, load=load, swap=swap, mem=mem, hb=heartbeat, now=now)
    def launchctl(self): return self._a["launchd"]
    def ps(self): return self._a["ps"]
    def swap(self): return self._a["swap"]
    def mem_pressure(self): return self._a["mem"]
    def loadavg(self): return self._a["load"]
    def exists(self, p): return self._a["hb"]
    def now(self): return self._a["now"]
    def own_pid(self): return 1234


def test_idle_machine():
    assert not idle.check(FakeProbe()).busy


@pytest.mark.parametrize("kw,needle", [
    (dict(launchd=LAUNCHD_BUSY), "se.skylink.nightly"),
    (dict(ps=PS_RESCUE), "colima"),
    (dict(ps=PS_SKY), "skylink-station"),
    (dict(load=(6.0, 8)), "load"),
    (dict(swap="total = 4096.00M  used = 3000.00M  free = 1.00M"), "swap"),
    (dict(swap="total = 4.00G  used = 3.00G  free = 1.00G"), "swap"),
    (dict(mem="System-wide memory free percentage: 9%"), "free memory"),
    (dict(heartbeat=True), "heartbeat"),
])
def test_busy_signals(kw, needle):
    r = idle.check(FakeProbe(**kw))
    assert r.busy and any(needle in x for x in r.reasons)


def test_own_process_and_disabled_job_ignored():
    ps = " 1234 90.0 python proploop preflight skylink\n"
    assert not idle.check(FakeProbe(ps=ps)).busy


def test_window():
    assert idle.in_window(dt.datetime(2026, 1, 1, 8, 0))
    assert not idle.in_window(dt.datetime(2026, 1, 1, 16, 0))
    assert not idle.in_window(dt.datetime(2026, 1, 1, 23, 30))


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "spec").mkdir(); (tmp_path / "spec" / "a").write_text("1")
    lf = tmp_path.parent / (tmp_path.name + "-lock.json")
    locks.write_lockfile(tmp_path, lf, ("spec",))
    return tmp_path, lf


def test_preflight_busy_exit12_and_report(repo, tmp_path):
    root, lf = repo
    rc = cli.preflight(root, lf, tmp_path / "nopause", probe=FakeProbe(launchd=LAUNCHD_BUSY))
    assert rc == 12 and "SkyLink has priority" in (root / "STATUS.md").read_text()


def test_preflight_outside_window_exit13(repo, tmp_path):
    root, lf = repo
    assert cli.preflight(root, lf, tmp_path / "nopause", probe=FakeProbe(now=dt.datetime(2026, 11, 30, 22, 0))) == 13


def test_preflight_go(repo, tmp_path):
    root, lf = repo
    assert cli.preflight(root, lf, tmp_path / "nopause", probe=FakeProbe()) == 0


def test_pause_beats_idle(repo, tmp_path):
    root, lf = repo
    flag = tmp_path / "P"; flag.touch()
    assert cli.preflight(root, lf, flag, probe=FakeProbe()) == 10
