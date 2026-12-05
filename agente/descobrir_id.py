"""Descobre o ID da conta do Instagram ligada ao token (não imprime o token)."""
import json, os, urllib.parse, urllib.request, urllib.error
AQUI = os.path.dirname(os.path.abspath(__file__))
cfg = {}
for l in open(os.path.join(AQUI, ".env"), encoding="utf-8"):
    if "=" in l and not l.startswith("#"):
        k, v = l.strip().split("=", 1)
        cfg[k] = v
tok = cfg["IG_ACCESS_TOKEN"]
try:
    r = urllib.request.urlopen("https://graph.facebook.com/v21.0/me/accounts?" + urllib.parse.urlencode(
        {"fields": "name,instagram_business_account{id,username}", "access_token": tok}), timeout=60)
    print(json.dumps(json.loads(r.read()), ensure_ascii=False, indent=1))
except urllib.error.HTTPError as e:
    print("ERRO", e.code, e.read().decode()[:500])
