from obsidian_interactive_graph.plugin import find_best_target


NODES = {
    "Example page/docs/optional/Test": {},
    "Example page/docs/Test": {},
    "Example page/docs/Example": {},
    "Example page/index": {},
}


def test_find_best_target_normal():
    assert find_best_target(NODES, "Test") == "Example page/docs/Test"
    assert find_best_target(NODES, "Example") == "Example page/docs/Example"
    assert find_best_target(NODES, "index") == "Example page/index"


def test_find_best_target_returns_empty_string_when_nothing_matches():
    assert find_best_target(NODES, "Missing") == ""
    assert find_best_target({}, "Missing") == ""


def test_find_best_target_prefers_shortest_path():
    nodes = {
        "Example page/a/b/Test": {},
        "Example page/Test": {},
    }
    assert find_best_target(nodes, "Test") == "Example page/Test"


def test_find_best_target_does_not_match_parent_directories():
    # A page "Test" must not be invented from "Test/Child" (see PR #12).
    nodes = {"Example page/docs/Test/Child": {}}
    assert find_best_target(nodes, "Test") == ""


def test_find_best_target_treats_regex_characters_literally():
    nodes = {
        "Example page/docs/fooXbar": {},
        "Example page/docs/foo.bar": {},
        "Example page/docs/a(b": {},
        "Example page/docs/C++": {},
    }
    assert find_best_target(nodes, "foo.bar") == "Example page/docs/foo.bar"
    assert find_best_target(nodes, "a(b") == "Example page/docs/a(b"
    assert find_best_target(nodes, "C++") == "Example page/docs/C++"
