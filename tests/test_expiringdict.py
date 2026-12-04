import pytest

from expiring_dict import ExpiringDict


class _Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


@pytest.fixture
def clock(monkeypatch):
    clock = _Clock()
    monkeypatch.setattr("expiring_dict.expiringdict.time", clock)
    return clock


def test_init():
    ExpiringDict()


def test_no_ttl():
    d = ExpiringDict()
    d["key"] = "value"
    assert len(d._ExpiringDict__keys) == 0


def test_class_ttl(clock):
    d = ExpiringDict(ttl=0.01, interval=0.005)
    d["key"] = "should be gone"
    assert len(d) == 1
    clock.advance(0.006)
    d.flush()
    assert len(d) == 1
    clock.advance(0.005)
    d.flush()
    assert len(d) == 0


def test_set_ttl(clock):
    d = ExpiringDict(interval=0.005)
    d.ttl("key", "expire", 0.01)
    assert len(d) == 1
    clock.advance(0.006)
    d.flush()
    assert len(d) == 1
    clock.advance(0.005)
    d.flush()
    assert len(d) == 0


def test_dict_ops():
    ed = ExpiringDict()
    ed["one"] = 1
    ed["two"] = 2
    ed["three"] = 3
    d = dict()
    d["one"] = 1
    d["two"] = 2
    d["three"] = 3
    assert [x for x in d] == [x for x in ed]
    assert [k for k in d.keys()] == [k for k in ed.keys()]
    assert [v for v in d.values()] == [v for v in ed.values()]
    assert [i for i in d.items()] == [i for i in ed.items()]
    assert "one" in ed


def test_class_ttl_twice(clock):
    d = ExpiringDict(ttl=0.01, interval=0.005)
    d["key"] = "should be gone"
    assert len(d) == 1
    clock.advance(0.006)
    d.flush()
    assert len(d) == 1
    clock.advance(0.005)
    d.flush()
    assert len(d) == 0
    d["key"] = "should be gone"
    assert len(d) == 1
    clock.advance(0.006)
    d.flush()
    assert len(d) == 1
    clock.advance(0.005)
    d.flush()
    assert len(d) == 0


def test_class_reset_ttl_with_reinsert(clock):
    d = ExpiringDict(ttl=0.01, interval=0.001)
    d["key"] = "should be reset"
    assert len(d) == 1
    clock.advance(0.006)
    d.flush()
    assert len(d) == 1
    d["key"] = "should be reset"
    clock.advance(0.005)
    d.flush()
    assert len(d) == 1
    clock.advance(0.006)
    d.flush()
    assert len(d) == 0


def test_class_ttl_reinsert_after_delete(clock):
    d = ExpiringDict(ttl=0.01, interval=0.005)
    d["key"] = "should be gone"
    assert len(d) == 1
    clock.advance(0.006)
    d.flush()
    assert len(d) == 1
    del d["key"]
    assert len(d) == 0
    clock.advance(0.005)
    d.flush()
    assert len(d) == 0
    d["key"] = "should be gone"
    assert len(d) == 1
    clock.advance(0.006)
    d.flush()
    assert len(d) == 1
    clock.advance(0.005)
    d.flush()
    assert len(d) == 0
