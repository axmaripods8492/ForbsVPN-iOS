import base64
import hashlib
import io
import json
import os
import pathlib
import subprocess
import tarfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

repo = os.environ["GITHUB_REPOSITORY"]
branch = os.environ["GITHUB_REF_NAME"]
api = f"https://api.github.com/repos/{repo}"
release_id = 461866727
ref = "41252cf1ccf99efc150b9d4ffc2c59aa1cc8c0a5"
run = os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"]
expected = {
    "ForbsVPN-Android.apk": "74eb1fc88d9274be47572bb8b935a6ab1dc9cd626462e88ee8b7110569f0a428",
    "ForbsVPN.exe": "067b7f96b7284810c1945268f70f5dab1be2e07265f8c6b513ff35aae60a4653",
    "Android-Windows-NOTICES.zip": "6d55fb0b1456c48be84948f1fc7a28776ddd67571375abee23d8937cdf153252",
}

def api_call(url, method="GET", data=None, mime="application/json"):
    headers = {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Content-Type": mime, "User-Agent": "Forbs-release"}
    if isinstance(data, dict):
        data = json.dumps(data).encode()
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)

def draft():
    result = api_call(f"{api}/releases/{release_id}")
    if not result["draft"] or result["target_commitish"] != ref:
        raise RuntimeError("Release or target changed")
    return result

def fetch_chunk(sha):
    blob = api_call(f"{api}/git/blobs/{sha}")
    data = base64.b64decode(blob["content"])
    if hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() != sha:
        raise ValueError("Invalid transfer segment")
    return data

draft()
key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
public = key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
api_call(f"{api}/contents/transfer/{run}.pub", "PUT", {"message":"Start draft asset transfer", "branch":branch, "content":base64.b64encode(public).decode()})
for attempt in range(120):
    try:
        msg = api_call(f"{api}/contents/transfer/{run}.json?ref={branch}")
        manifest = json.loads(base64.b64decode(msg["content"]))
        break
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        time.sleep(8)
else:
    raise TimeoutError("Transfer did not arrive")
secret = key.decrypt(base64.b64decode(manifest["key"]), padding.OAEP(padding.MGF1(hashes.SHA256()), hashes.SHA256(), None))
with ThreadPoolExecutor(max_workers=3) as pool:
    encrypted = b"".join(pool.map(fetch_chunk, manifest["chunks"]))
plain = AESGCM(secret).decrypt(encrypted[:12], encrypted[12:], None)
out = pathlib.Path(os.environ["RUNNER_TEMP"]) / "assets"
out.mkdir(exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(plain)) as package:
    if set(package.getnames()) != set(expected):
        raise ValueError("Unexpected files")
    for name, digest in expected.items():
        member = package.getmember(name)
        if not member.isfile():
            raise ValueError(name)
        raw = package.extractfile(member).read()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(name)
        (out / name).write_bytes(raw)
checksums = "SHA256SUMS-Android-Windows.txt"
(out / checksums).write_text("".join(f"{digest}  {name}\n" for name, digest in expected.items()), encoding="utf-8")
mimes = {"ForbsVPN.exe":"application/octet-stream", "ForbsVPN-Android.apk":"application/vnd.android.package-archive", "Android-Windows-NOTICES.zip":"application/zip", checksums:"text/plain"}
for name, mime in mimes.items():
    file = out / name
    digest = "sha256:" + hashlib.sha256(file.read_bytes()).hexdigest()
    existing = next((a for a in draft()["assets"] if a["name"] == name), None)
    if existing is None:
        url = f"https://uploads.github.com/repos/{repo}/releases/{release_id}/assets?name={name}"
        existing = api_call(url, "POST", file.read_bytes(), mime)
    if existing.get("digest") != digest or existing["size"] != file.stat().st_size:
        raise ValueError("Release asset content mismatch: " + name)
    print("Verified", name, file.stat().st_size, digest, flush=True)
current = draft()
section = """### Android и Windows

В разделе **Assets** доступны две дополнительные сборки Forbs VPN.

| Платформа | Файл | Состав |
| --- | --- | --- |
| Android ARM64 и ARMv7 | `ForbsVPN-Android.apk` | APK с нативным ядром Libbox |
| Windows x64 | `ForbsVPN.exe` | Приложение со встроенными Xray, sing-box и Wintun |

Контрольные суммы этих файлов приведены в `SHA256SUMS-Android-Windows.txt`. Уведомления о лицензиях собраны в `Android-Windows-NOTICES.zip`. Проверены форматы файлов и их контрольные суммы после загрузки. Работа VPN на устройствах с Android и Windows в рамках этого релиза не проверялась.

"""
body = current.get("body") or ""
if "### Android и Windows" not in body:
    body = section + "### Сборка для iPhone\n\n" + body
api_call(f"{api}/releases/{release_id}", "PATCH", {"name":"Forbs VPN · iOS, Android и Windows · тестовая сборка", "body":body})
