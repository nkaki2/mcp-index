#!/usr/bin/env python3
"""公式MCPレジストリ (registry.modelcontextprotocol.io) を同期し静的索引を生成する。

設計方針:
- 認証不要・メタデータCC0。検索ごとの直接問い合わせはせず、日次同期前提。
- レート制限の数値は未公表のため、ページ間隔を空け、429/5xx は指数バックオフ。
- 取得に失敗した場合は既存索引 (data/registry-index.json) を壊さず終了コード0で抜ける
  (古い索引が残る形で劣化する)。--strict 指定時のみ失敗を終了コード1にする。
- 全件は数万件規模のため、既定では上限ページ数で打ち切り、件数と打ち切りを明記する。
  全件取得は --max-pages 0 (無制限) を明示したときのみ。
- キー要否・接続方式は server.json の宣言から機械判定し「宣言上」と明記する。
"""
import argparse, json, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://registry.modelcontextprotocol.io/v0.1/servers"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "registry-index.json"
UA = "mcp-index-sync/0.1 (static index; daily sync)"

def fetch_page(cursor, limit, timeout=30):
    q = f"?version=latest&limit={limit}"
    if cursor:
        from urllib.parse import quote
        q += f"&cursor={quote(cursor, safe='')}"
    req = urllib.request.Request(BASE + q, headers={"User-Agent": UA, "Accept": "application/json"})
    delay = 2.0
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 4:
                wait = delay * (2 ** attempt)
                print(f"HTTP {e.code}, retry in {wait:.0f}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 4:
                wait = delay * (2 ** attempt)
                print(f"{e}, retry in {wait:.0f}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise

def judge(server):
    remotes = server.get("remotes") or []
    packages = server.get("packages") or []
    transport = ("リモート/ローカル両方" if remotes and packages else
                 "リモートHTTP" if remotes else
                 "ローカル実行" if packages else "未確認")
    required_secret = optional_secret = False
    for p in packages:
        for v in p.get("environmentVariables") or []:
            if v.get("isSecret"):
                if v.get("isRequired"): required_secret = True
                else: optional_secret = True
    for r in remotes:
        for h in r.get("headers") or []:
            if h.get("isSecret"):
                if h.get("isRequired"): required_secret = True
                else: optional_secret = True
    key = "必要" if required_secret else "任意/未確認" if optional_secret else "不要"
    return transport, key

def slim(entry):
    s = entry.get("server") or {}
    meta = (entry.get("_meta") or {}).get("io.modelcontextprotocol.registry/official") or {}
    transport, key = judge(s)
    name = s.get("name", "")
    return {
        "name": name,
        "title": s.get("title") or name,
        "description": s.get("description", ""),
        "version": s.get("version", ""),
        "transport": transport,
        "key_required": key,
        "key_basis": "宣言上 (server.json)",
        "remote_urls": [r.get("url", "") for r in (s.get("remotes") or [])][:3],
        "packages": [f"{p.get('registryType','')}:{p.get('identifier','')}" for p in (s.get("packages") or [])][:3],
        "website": s.get("websiteUrl", ""),
        "repository": (s.get("repository") or {}).get("url", ""),
        "status": meta.get("status", ""),
        "updated_at": meta.get("updatedAt", ""),
        "layer": "registry",
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=100, help="ページサイズ")
    ap.add_argument("--max-pages", type=int, default=20, help="取得ページ上限 (0=無制限)")
    ap.add_argument("--interval", type=float, default=1.0, help="ページ間隔秒")
    ap.add_argument("--strict", action="store_true", help="失敗時に終了コード1")
    args = ap.parse_args()
    items, cursor, pages, truncated = [], None, 0, False
    try:
        while True:
            data = fetch_page(cursor, args.limit)
            servers = data.get("servers") or []
            items.extend(slim(e) for e in servers)
            pages += 1
            cursor = (data.get("metadata") or {}).get("nextCursor")
            print(f"page {pages}: +{len(servers)} (total {len(items)})", file=sys.stderr)
            if not cursor:
                break
            if args.max_pages and pages >= args.max_pages:
                truncated = True
                break
            time.sleep(args.interval)
    except Exception as e:
        print(f"同期失敗: {e}。既存索引を保持します。", file=sys.stderr)
        return 1 if args.strict else 0
    if not items:
        print("取得0件。既存索引を保持します。", file=sys.stderr)
        return 1 if args.strict else 0
    payload = {
        "source": "Official MCP Registry (registry.modelcontextprotocol.io), metadata CC0 1.0",
        "synced_at": datetime.now(timezone.utc).isoformat(),
        "count": len(items),
        "truncated": truncated,
        "note": "キー要否・接続方式は server.json の自己申告からの機械判定。OAuth型は「不要」と誤判定しうる。",
        "items": items,
    }
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    tmp.replace(OUT)  # 原子的に置換し、途中失敗で壊さない
    print(f"{len(items)} items -> {OUT} (truncated={truncated})")
    return 0

if __name__ == "__main__":
    sys.exit(main())
