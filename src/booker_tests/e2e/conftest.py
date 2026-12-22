import os


def pytest_configure(config):
    # playwright configure
    config.option.headed = False
    config.option.browser_channel = "chromium"
    config.option.output = os.path.join("test_reports", "playwright")
    config.option.screenshot = "only-on-failure"
    config.option.video = "retain-on-failure"
    config.option.slowmo = 0
