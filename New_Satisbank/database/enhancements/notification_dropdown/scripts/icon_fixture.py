"""Serve the same existing Remix version from a TEST-ONLY local cache."""
from contextlib import contextmanager
from pathlib import Path
from werkzeug.wrappers import Response
OUT=Path(__file__).resolve().parents[1]
@contextmanager
def cached_icons(app):
    original=app.wsgi_app
    def wrapped(environ,start_response):
        path=environ.get("PATH_INFO","")
        if path.startswith("/__notifications_test_icons/"):
            name=path.rsplit("/",1)[-1]
            if name not in ("remixicon.css","remixicon.woff2"):return Response(status=404)(environ,start_response)
            return Response((OUT/"test_assets"/name).read_bytes(),content_type="text/css" if name.endswith("css") else "font/woff2")(environ,start_response)
        response=Response.from_app(original,environ)
        if response.mimetype=="text/html":
            raw=response.get_data()
            for url in (b"https://cdn.jsdelivr.net/npm/remixicon/fonts/remixicon.css",b"https://cdn.jsdelivr.net/npm/remixicon@4.6.0/fonts/remixicon.css"):
                raw=raw.replace(url,b"/__notifications_test_icons/remixicon.css")
            response.set_data(raw)
        return response(environ,start_response)
    app.wsgi_app=wrapped
    try:yield
    finally:app.wsgi_app=original
