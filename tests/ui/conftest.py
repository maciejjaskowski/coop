import threading
import time

import pytest
import uvicorn

sync_api = pytest.importorskip("playwright.sync_api")

from interactive_docs import storage
from interactive_docs.app import app

LOOPBACK_HOST = "127.0.0.1"
EPHEMERAL_PORT = 0
STARTUP_POLL_SECONDS = 0.01
CHROME_CHANNEL = "chrome"
DEFAULT_VIEWPORT = {"width": 1280, "height": 720}
NO_BROWSER_REASON = "neither bundled Chromium nor Chrome is installed"


class Hub:
    def __init__(self):
        self.server = None
        self.thread = None
        self.port = EPHEMERAL_PORT

    @property
    def url(self):
        return f"http://{LOOPBACK_HOST}:{self.port}"

    def start(self, served_app=app):
        config = uvicorn.Config(served_app, host=LOOPBACK_HOST, port=self.port, log_level="warning")
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, daemon=True)
        self.thread.start()
        while not self.server.started:
            time.sleep(STARTUP_POLL_SECONDS)
        self.port = self.server.servers[0].sockets[0].getsockname()[1]

    def stop(self):
        self.server.should_exit = True
        self.thread.join()


@pytest.fixture
def hub(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    running_hub = Hub()
    running_hub.start()
    yield running_hub
    if running_hub.thread.is_alive():
        running_hub.stop()


@pytest.fixture
def sensitive_mode_off(monkeypatch):
    monkeypatch.setattr(storage, "SENSITIVE", False)


@pytest.fixture
def browser():
    with sync_api.sync_playwright() as playwright:
        try:
            launched = playwright.chromium.launch()
        except sync_api.Error:
            try:
                launched = playwright.chromium.launch(channel=CHROME_CHANNEL)
            except sync_api.Error:
                pytest.skip(NO_BROWSER_REASON)
        yield launched
        launched.close()


@pytest.fixture
def viewport():
    return DEFAULT_VIEWPORT


@pytest.fixture
def page(browser, hub, viewport):
    return browser.new_page(viewport=viewport)
