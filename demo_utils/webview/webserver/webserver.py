from asyncio.futures import Future
from demo_utils import SingletonMeta
from demo_utils.asyncio.runner import Runner
from flask import Flask, render_template, request
from flask_socketio import Namespace, SocketIO
import asyncio
from pathlib import Path
import logging

class WebServerRunnerActions(Runner):
    
    def add_task(self, task) -> Future:
        return asyncio.run_coroutine_threadsafe(task, self.loop)

class WebServerRunnerApp(Runner):
    
    def __init__(self, host="0.0.0.0", port=7000, debug=False):
        super().__init__()
        self._host = host
        self._port = port
        self._debug = debug

    async def build_run_task(self, app: Flask, socketio: SocketIO):
        socketio.run(app, host=self._host, port=self._port, debug=self._debug, allow_unsafe_werkzeug=True)

    def run_app(self, app, socketio) -> Future:
        coro = self.build_run_task(app, socketio)
        return asyncio.run_coroutine_threadsafe(coro, self.loop)

class Webserver(Namespace, metaclass=SingletonMeta):

    def __init__(self):
        super().__init__()
        self._runner_actions = WebServerRunnerActions()
        self._runner_app = WebServerRunnerApp()
        curr_dir = Path(__file__).parent
        root_path = curr_dir.parent
        self._app = Flask(__name__, root_path=root_path, template_folder=".", 
                static_url_path="",
                static_folder=root_path)
        self._app.add_url_rule("/", "home", self.change_webview)
        self._socketio = SocketIO(self._app)
        self._html = None
        self.run_app(self._app, self._socketio)
    
    def add_task(func):
        def wrapper(self, *args, **kwargs):
            coro = func(self, *args, **kwargs)
            return self._runner_actions.add_task(coro)
        return wrapper

    @add_task
    async def update_image(self, image):
        self._socketio.emit("image", {"data": image})

    @add_task
    async def update_text(self, text):
        self._socketio.emit("text", {"data": text})
    
    @add_task
    async def update_state(self, state, text, num_people):
        self._socketio.emit("state", {"state": state,
                                        "text": text, 
                                        "num_people": num_people})
    
    @add_task
    async def update_js(self, js):
        self._socketio.emit("js", {"data": js})
    
    def change_webview(self, *args, **kwargs):
        if self._html is None:
            raise Exception("You need set a webview")
        root_folder = f"{self._html.name}/html"
        template = root_folder + "/index.html"
        self._app.static_folder = root_folder
        return render_template(template)

    def page_changed(self):
        self._socketio.emit("page_changed")

    def run_app(self, app, socketio):
        self._runner_app.run_app(app, socketio)
    
    @property
    def html(self):
        return self._html

    @html.setter
    def html(self, x):
        self._html = x
        self.page_changed()

if __name__ == "__main__":
    from action_servers.pepper.webview.webview_html import SocialWebViewHtml
    webserver = Webserver()
    input()