from database.queries import has_premium


def test_premium_module_exists():
    assert callable(has_premium)
