import json, base64, urllib.request, urllib.error, ssl, sys

def main():
    req = json.load(open("request.json"))
    url = req["url"]
    method = req.get("method", "GET").upper()
    headers = req.get("headers", {})
    body = req.get("body")
    if isinstance(body, (dict, list)):
        body = json.dumps(body).encode()
        headers.setdefault("content-type", "application/json")
    elif isinstance(body, str):
        body = body.encode()
    out = {"url": url, "method": method}
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    r = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(r, timeout=60, context=ctx)
        status = resp.status
        hdrs = dict(resp.headers)
        data = resp.read()
    except urllib.error.HTTPError as e:
        status = e.code
        hdrs = dict(e.headers)
        data = e.read()
    except Exception as e:
        status = -1
        hdrs = {}
        data = ("ERR " + repr(e)).encode()
    try:
        text = data.decode("utf-8", "replace")
    except Exception:
        text = base64.b64encode(data).decode()
    out["status"] = status
    out["headers"] = hdrs
    out["body"] = text[:60000]
    out["body_len"] = len(data)
    json.dump(out, open("response.json", "w"), indent=1, ensure_ascii=False)
    print("done", status, len(data))

main()
