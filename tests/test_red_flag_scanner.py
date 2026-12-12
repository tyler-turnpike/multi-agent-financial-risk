from backend.tools.red_flag_scanner import scan


def keywords(text):
    return {f["keyword"] for f in scan(text)}


def test_negated_going_concern_is_not_a_flag():
    assert "going-concern" not in keywords("EY issued an unqualified opinion with no going-concern language.")
    assert "going-concern" not in keywords("No going-concern issues noted.")


def test_affirmed_going_concern_is_critical():
    flags = scan("The auditor included a going-concern explanatory paragraph.")
    assert any(f["keyword"] == "going-concern" and f["severity"] == "critical" for f in flags)


def test_negation_does_not_leak_across_sentences():
    assert "going concern" in keywords("No dividend was paid. Substantial doubt about our ability to continue as a going concern.")


def test_whole_words_only():
    assert "default" not in keywords("Settings use the defaults.")
    assert "restate" not in keywords("The interstate network grew.")
