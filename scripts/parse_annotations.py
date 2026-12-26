#!/usr/bin/env python3
"""人手層メモ (mcp-servers-personal-*.md) を data/annotations.json に変換する。

見出し ### N-M. タイトル【種別】 を1項目とし、本文の箇条書きから
提供者/できること/接続方式/APIキー/Muse見込み/出典 を抽出する。
箇条書き形式でない項目 (複数サーバのまとめ等) は本文をそのまま notes に入れる。
分野は章番号から、キー要否・接続方式は本文キーワードから機械推定し、
推定であることを key_basis / transport_basis に明記する。
"""
import json, re, sys
from pathlib import Path

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "workspace/notes/mcp-servers-personal-2026-12-27.md"
OUT = Path(__file__).resolve().parent.parent / "data" / "annotations.json"

CATEGORIES = {
    "1": "日本の公的データ",
    "2": "海外の公的・学術",
    "3": "人口・政策・選挙・統計",
    "4": "医療",
}
# 分野タグの追加推定 (タイトル+本文のキーワード)
TAG_RULES = [
    ("地理・防災", r"地理|都市|浸水|土砂|災害|地図|3D都市|メッシュ|標高|地震"),
    ("気象", r"気象|天気|予報|台風|警報"),
    ("統計", r"統計|e-Stat|人口|国勢|パネル"),
    ("選挙・政治", r"選挙|国会|政治|議員|法案"),
    ("学術・文献", r"論文|文献|学術|CiNii|J-STAGE|arXiv|引用"),
    ("図書", r"図書|蔵書|NDL|書誌"),
    ("医療", r"医療|医薬|疾患|臨床|PubMed|健康"),
    ("経済・金融", r"経済|金融|地価|不動産|企業|EDINET|日銀|FRED"),
    ("交通", r"交通|乗換|鉄道|時刻表"),
    ("法令・行政", r"法令|行政|補助金|手続"),
    ("環境・宇宙", r"地球観測|衛星|NASA|JAXA|環境|気候"),
    ("知識", r"Wikidata|Wikipedia|知識"),
]

def guess_key(text):
    t = text
    if re.search(r"APIキー: 不要|キー不要|認証なし|ログイン不要|アカウント不要", t) and not re.search(r"APIキー: 必要|キー必須|キーが必要", t):
        return "不要", "本文記載"
    if re.search(r"APIキー: 必要|キー必須|キーが必要|アプリケーションIDが必要|appid.*必要|アカウント連携|OAuth|アカウント.*必要|登録.*必要", t):
        return "必要", "本文記載"
    if re.search(r"任意|要否未確認|未確認", t):
        return "任意/未確認", "本文記載"
    return "未確認", "判定材料なし"

def guess_transport(text):
    remote = bool(re.search(r"リモートHTTP|リモート接続|公開ホスト|ホスト版", text))
    local = bool(re.search(r"ローカルstdio|ローカル実行|ローカル起動|自己ホスト|セルフホスト|clone", text))
    if remote and local: return "リモート/ローカル両方"
    if remote: return "リモートHTTP"
    if local: return "ローカル実行"
    return "未確認"

def main():
    text = SRC.read_text(encoding="utf-8")
    # 章見出し ## N. ... の位置を把握
    items = []
    parts = re.split(r"\n### ", text)
    for part in parts[1:]:
        lines = part.splitlines()
        head = lines[0].strip()
        m = re.match(r"(\d+)-(\d+)\.\s*(.+)", head)
        if not m:
            continue
        chapter, num, title = m.group(1), m.group(2), m.group(3)
        kind = ""
        km = re.search(r"【([^】]+)】\s*$", title)
        if km:
            kind = km.group(1)
            title = title[:km.start()].strip()
        body = "\n".join(lines[1:]).strip()
        # 次の章見出し以降を切る
        body = re.split(r"\n## ", body)[0].strip()
        body = re.sub(r"\n---\s*$", "", body).strip()
        fields = {}
        notes_lines = []
        for line in body.splitlines():
            lm = re.match(r"- (提供者|できること|接続方式|APIキー|Muse見込み|出典|注意|参考[^:]*):\s*(.*)", line)
            if lm:
                fields[lm.group(1)] = lm.group(2).strip()
            elif line.strip():
                notes_lines.append(line.rstrip())
        urls = re.findall(r"https?://[^\s）)。、]+", body)
        key, key_basis = guess_key(body)
        tags = [name for name, pat in TAG_RULES if re.search(pat, title + body[:600])]
        items.append({
            "id": f"{chapter}-{num}",
            "title": title,
            "kind": kind or "未確認",
            "category": CATEGORIES.get(chapter, "その他"),
            "tags": tags,
            "provider": fields.get("提供者", ""),
            "summary": fields.get("できること", ""),
            "transport": guess_transport(body),
            "transport_detail": fields.get("接続方式", ""),
            "key_required": key,
            "key_basis": key_basis,
            "key_detail": fields.get("APIキー", ""),
            "muse_outlook": fields.get("Muse見込み", ""),
            "source": fields.get("出典", ""),
            "urls": list(dict.fromkeys(urls))[:6],
            "notes": "\n".join(notes_lines),
            "layer": "annotation",
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"generated_from": SRC.name, "count": len(items), "items": items},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(items)} items -> {OUT}")

if __name__ == "__main__":
    main()
