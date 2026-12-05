"""Calls Onshape's REST API from inside the signed-in, tunnelled Chrome (fetch with the session's cookies),
so every request leaves through the same browser and network as the sign-in."""
import base64, json, time
from playwright.sync_api import sync_playwright

JS_API = """
async ({method, path, body, xsrf}) => {
  const headers = {'Accept': 'application/json;charset=UTF-8; qs=0.09', 'X-XSRF-TOKEN': xsrf};
  const init = {method, headers, credentials: 'include'};
  if (body !== null && body !== undefined) {
    headers['Content-Type'] = 'application/json;charset=UTF-8; qs=0.09';
    init.body = JSON.stringify(body);
  }
  const r = await fetch(path, init);
  return {status: r.status, text: await r.text()};
}
"""
JS_UPLOAD = """
async ({path, b64, filename, fields, xsrf}) => {
  const bin = atob(b64); const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const fd = new FormData();
  for (const [k, v] of Object.entries(fields)) fd.append(k, String(v));
  fd.append('file', new Blob([bytes], {type: 'application/octet-stream'}), filename);
  const r = await fetch(path, {method: 'POST', credentials: 'include', body: fd,
                               headers: {'Accept': 'application/json;charset=UTF-8; qs=0.09', 'X-XSRF-TOKEN': xsrf}});
  return {status: r.status, text: await r.text()};
}
"""


class OS:
    def __init__(self):
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.connect_over_cdp("http://127.0.0.1:9222")
        self.ctx = self.browser.contexts[0]
        pages = [p for p in self.ctx.pages if p.url.startswith("https://cad.onshape.com")]
        self.page = pages[0] if pages else self.ctx.pages[0]
        if not self.page.url.startswith("https://cad.onshape.com"):
            self.page.goto("https://cad.onshape.com/documents", wait_until="domcontentloaded", timeout=90000)
        self.calls = 0

    def xsrf(self):
        for c in self.ctx.cookies("https://cad.onshape.com"):
            if c["name"] == "XSRF-TOKEN":
                return c["value"]
        return ""

    def api(self, method, path, body=None, ok=(200, 201, 204)):
        self.calls += 1
        r = self.page.evaluate(JS_API, {"method": method, "path": path, "body": body, "xsrf": self.xsrf()})
        try:
            data = json.loads(r["text"]) if r["text"] else None
        except json.JSONDecodeError:
            data = r["text"]
        if r["status"] not in ok:
            raise RuntimeError(f"{method} {path} -> {r['status']}: {str(r['text'])[:600]}")
        return data

    def upload(self, path, file_path, filename, fields):
        self.calls += 1
        b64 = base64.b64encode(open(file_path, "rb").read()).decode()
        r = self.page.evaluate(JS_UPLOAD, {"path": path, "b64": b64, "filename": filename,
                                           "fields": fields, "xsrf": self.xsrf()})
        if r["status"] not in (200, 201):
            raise RuntimeError(f"upload {filename} -> {r['status']}: {r['text'][:600]}")
        return json.loads(r["text"])

    def close(self):
        try:
            self._pw.stop()
        except Exception:
            pass
