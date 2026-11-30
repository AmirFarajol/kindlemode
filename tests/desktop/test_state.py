from kindlemode.state import PersistentEffects


def test_mark_and_clear(tmp_path):
    s = PersistentEffects(tmp_path / "x" / "effects.json")
    assert s.active() == set()
    s.mark("a")
    s.mark("b")
    assert s.active() == {"a", "b"}
    s.clear("a")
    assert s.active() == {"b"}
    s.clear("b")
    assert not s.path.exists(), "file is removed when nothing is active"


def test_corrupt_file_is_treated_as_empty(tmp_path):
    p = tmp_path / "effects.json"
    p.write_text("{not json")
    assert PersistentEffects(p).active() == set()
