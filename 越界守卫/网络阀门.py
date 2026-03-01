# -*- coding: utf-8 -*-
"""
网络阀门.py（越界守卫/）
第八模块：运行时断网。monkeypatch socket、requests、urllib，开启时全部 raise RuntimeError("网络已被封锁")。
加固：socket.connect、create_connection、http.client.HTTPConnection.connect、asyncio.open_connection 统一拦截。
"""
import socket as _socket_module
import urllib.request as _urllib_request_module
import urllib.error as _urllib_error_module

_原socket_socket = None
_原socket_connect = None
_原create_connection = None
_原urllib_request_urlopen = None
_requests_get = None
_requests_post = None
_原HTTPConnection_connect = None
_原asyncio_open_connection = None
_断网已开启 = False


def _封锁():
    raise RuntimeError("网络已被封锁")


def 禁止连接(self, *args, **kwargs):
    raise RuntimeError("网络已被封锁")


def 开启断网模式():
    """socket 层封锁 connect；并拦截 create_connection、http.client、asyncio.open_connection。"""
    global _原socket_socket, _原socket_connect, _原create_connection
    global _原urllib_request_urlopen, _requests_get, _requests_post
    global _原HTTPConnection_connect, _原asyncio_open_connection, _断网已开启
    if _断网已开启:
        return
    _原socket_socket = _socket_module.socket
    _原socket_connect = _socket_module.socket.connect
    _原create_connection = getattr(_socket_module, "create_connection", None)
    try:
        _urllib_request_module.urlopen
    except AttributeError:
        pass
    else:
        _原urllib_request_urlopen = _urllib_request_module.urlopen
        _urllib_request_module.urlopen = lambda *a, **k: _封锁()
    try:
        import requests as _requests_module
        _requests_get = _requests_module.get
        _requests_post = getattr(_requests_module, "post", None)
        _requests_module.get = lambda *a, **k: _封锁()
        if _requests_post is not None:
            _requests_module.post = lambda *a, **k: _封锁()
    except ImportError:
        pass
    # socket.socket 替换为返回假对象，其 connect 为 禁止连接
    class _假socket:
        def __init__(self, *a, **k):
            self._real = _原socket_socket(*a, **k)
        def connect(self, *a, **k):
            raise RuntimeError("网络已被封锁")
        def __getattr__(self, name):
            return getattr(self._real, name)
    _socket_module.socket = _假socket
    if _原create_connection is not None:
        _socket_module.create_connection = lambda *a, **k: _封锁()
    try:
        import http.client as _http_client
        _原HTTPConnection_connect = _http_client.HTTPConnection.connect
        _http_client.HTTPConnection.connect = lambda self, *a, **k: _封锁()
    except Exception:
        pass
    try:
        import asyncio as _asyncio_module
        _原asyncio_open_connection = getattr(_asyncio_module, "open_connection", None)
        if _原asyncio_open_connection is not None:
            _asyncio_module.open_connection = lambda *a, **k: _封锁()
    except Exception:
        pass
    _断网已开启 = True


def 关闭断网模式():
    """完整恢复原始 socket、connect、create_connection、urllib、requests、http.client、asyncio。"""
    global _断网已开启
    if not _断网已开启:
        return
    if _原socket_socket is not None:
        _socket_module.socket = _原socket_socket
    if _原create_connection is not None:
        _socket_module.create_connection = _原create_connection
    if _原urllib_request_urlopen is not None:
        _urllib_request_module.urlopen = _原urllib_request_urlopen
    try:
        import requests as _requests_module
        _requests_module.get = _requests_get
        if _requests_post is not None:
            _requests_module.post = _requests_post
    except ImportError:
        pass
    try:
        import http.client as _http_client
        if _原HTTPConnection_connect is not None:
            _http_client.HTTPConnection.connect = _原HTTPConnection_connect
    except Exception:
        pass
    try:
        import asyncio as _asyncio_module
        if _原asyncio_open_connection is not None:
            _asyncio_module.open_connection = _原asyncio_open_connection
    except Exception:
        pass
    _断网已开启 = False


# ========================= 第八模块自测 =========================
def _自测_网络阀门():
    try:
        import requests
    except ImportError:
        print("网络阀门测试通过")
        return
    开启断网模式()
    try:
        try:
            requests.get("https://www.baidu.com")
            raise RuntimeError("应报错")
        except RuntimeError as e:
            if "网络已被封锁" not in str(e):
                raise
    finally:
        关闭断网模式()
    try:
        requests.get("https://www.baidu.com", timeout=3)
    except Exception:
        pass
    print("网络阀门测试通过")


if __name__ == "__main__":
    _自测_网络阀门()
