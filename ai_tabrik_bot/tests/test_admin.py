from admin.handlers import is_admin


def test_admin_access():
    original = __import__('config.settings', fromlist=['settings']).settings.super_admin_id
    settings = __import__('config.settings', fromlist=['settings']).settings
    settings.super_admin_id = 42
    assert is_admin(42)
    assert not is_admin(43)
    settings.super_admin_id = original
