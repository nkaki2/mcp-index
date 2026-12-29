#!/usr/bin/env python3
"""data/annotations.json に一般向けフィールドを追加する (冪等)。

追加フィールド:
- plain_title / plain_title_en: 日常語のタイトル
- connect_url: 会話に貼る接続先URL (単一で明確な場合のみ。なければ "")
- entry_level: instant (そのまま会話でOK) / oauth (ログインだけ必要) / setup (事前準備あり)
- muse_status: verified (実接続確認済み) / likely (接続できる見込み・未確認) / untested
- starter_prompts: {"ja": ..., "en": ...} 貼るだけで動く提案型の会話文
- provider_type: official (公的機関・公式) / third_party (第三者運営) / individual (個人運営)
- access_scope: read_only (見るだけ) / write_possible (更新・送信あり)
- privacy_notice / privacy_notice_en: カードに表示する注意書き1行
- verified_at / verified_endpoint / verified_repo_url: 実接続確認済みの場合のみ
- recheck_required: 未確認、または変更検知の基準が未取得なら true

判定方針: instant は「リモート型＋認証不要＋接続先URLが単一で明確」なものだけ。
複数サーバのまとめ項目 (〜系) は、URLがあっても代表1本を勝手に選ばないため setup とする。
提供元と操作範囲は既存注釈の公式／コミュニティ区分と説明から保守的に判定する。
分からないものは third_party / write_possible に寄せ、recheck_required=true とする。
レジストリ掲載だけでは公式・安全・読み取り専用とは判定しない。
parse_annotations.py で再生成した場合は、このスクリプトを続けて実行すること。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "data" / "annotations.json"

PLAIN = {  # id: (日本語, English)
    "1-1": ("土地の値段・浸水想定・学校や病院の場所（国土交通省）", "Land prices, flood risk, schools & hospitals (MLIT, Japan)"),
    "1-2": ("国土交通省の道路・河川・災害データ検索", "Search MLIT road, river & disaster data (Japan)"),
    "1-3": ("街の建物の3Dデータ（国土交通省 PLATEAU）", "3D building data of Japanese cities (PLATEAU)"),
    "1-4": ("補助金の検索（Jグランツ）", "Search Japanese government subsidies (J-Grants)"),
    "1-5": ("行政手続きの棚卸しデータ検索", "Search Japanese administrative procedure data"),
    "1-6": ("衛星で見た植生・地表温度・標高（JAXA）", "Vegetation, surface temperature & elevation from satellites (JAXA)"),
    "1-7": ("日本の公式統計（e-Stat）", "Official Japanese statistics (e-Stat)"),
    "1-8": ("日本の公式統計の表探し（e-Stat）", "Find official Japanese statistics tables (e-Stat)"),
    "1-9": ("日本の省庁データまとめて検索", "Search Japanese government data in one place"),
    "1-10": ("日本の公的データ9種類まとめて", "Nine kinds of Japanese public data"),
    "1-11": ("天気予報・警報・地震（気象庁データ）", "Weather forecasts, warnings & earthquakes (JMA data)"),
    "1-12": ("論文・図書・研究者の検索（CiNii）", "Search papers, books & researchers (CiNii)"),
    "1-13": ("日本語の文献を横断検索", "Search Japanese literature across libraries"),
    "1-14": ("国立国会図書館の蔵書検索", "Search the National Diet Library catalogue"),
    "1-15": ("国会の会議録を検索", "Search Japanese Diet (parliament) minutes"),
    "1-16": ("政治家の発言・選挙・政治資金のデータベース", "Politicians' speeches, elections & political funds database"),
    "1-17": ("日本の選挙データ探し", "Find Japanese election data"),
    "1-18": ("学術論文・法令・日銀統計", "Academic papers, laws & Bank of Japan statistics"),
    "1-19": ("企業の決算・法人情報", "Company financials & corporate information (Japan)"),
    "1-20": ("自治体のオープンデータ", "Japanese municipal open data"),
    "1-21": ("国土地理院の地図タイル", "Geospatial Information Authority of Japan map tiles"),
    "1-22": ("近くの図書館に本があるか検索（カーリル）", "Check which libraries hold a book (Calil)"),
    "1-23": ("電車・バスの時刻表データ", "Train & bus timetable data (Japan)"),
    "1-24": ("乗換案内", "Train route planning (Japan)"),
    "2-1": ("NASAの地球観測データ", "NASA Earth observation data"),
    "2-2": ("ヨーロッパの天気予報（ECMWF）", "European weather forecasts (ECMWF)"),
    "2-3": ("世界銀行の開発データ", "World Bank development data"),
    "2-4": ("アメリカの経済統計（FRED）", "U.S. economic statistics (FRED)"),
    "2-5": ("世界の論文・引用データ（OpenAlex）", "Worldwide papers & citations (OpenAlex)"),
    "2-6": ("遺伝子の分類データ（NCBI）", "Gene classification data (NCBI)"),
    "2-7": ("世界のもの・人・場所の知識データ（Wikidata）", "Knowledge data on things, people & places (Wikidata)"),
    "2-8": ("Wikipedia運営のドキュメント検索", "Search Wikimedia documentation"),
    "2-9": ("世界の統計をまとめて検索（Data Commons）", "Search world statistics in one place (Data Commons)"),
    "2-10": ("アメリカの国勢調査データ", "U.S. Census data"),
    "2-11": ("Googleマップの場所検索", "Google Maps place search"),
    "2-12": ("地図・住所検索（Mapbox）", "Maps & address search (Mapbox)"),
    "2-13": ("世界の天気・地震・宇宙・環境", "World weather, earthquakes, space & environment"),
    "2-14": ("世界の学術論文検索", "Search academic papers worldwide"),
    "2-15": ("世界の地図・交通・政府データ", "World maps, transport & government data"),
    "3-1": ("日本の人口・政策・選挙データの入り口", "Entry points for Japanese population, policy & election data"),
    "3-2": ("国ごとの人口・経済データ（世界銀行）", "Population & economy by country (World Bank)"),
    "3-3": ("先進国の統計（OECD）", "Statistics of developed countries (OECD)"),
    "3-4": ("ヨーロッパの統計（Eurostat）", "European statistics (Eurostat)"),
    "3-5": ("世界の金融・経済データ（IMF）", "World finance & economy data (IMF)"),
    "3-6": ("国連のSDGs指標", "UN SDG indicators"),
    "3-7": ("社会・経済データまとめて", "Socio-economic data in one place"),
    "3-8": ("世界の統計データベース横断検索（DBnomics）", "Search world statistics databases (DBnomics)"),
    "3-9": ("世界の長期統計（Our World in Data）", "Long-run world statistics (Our World in Data)"),
    "3-10": ("世界の国別統計", "Statistics by country, worldwide"),
    "3-11": ("アメリカ政府の公開データ", "U.S. government public data"),
    "3-12": ("アメリカの経済分析データ", "U.S. economic analysis data"),
    "3-13": ("人口の個票データ（IPUMS）", "Population microdata (IPUMS)"),
    "3-14": ("アメリカの選挙データ", "U.S. election data"),
    "3-15": ("イギリスの公式統計（ONS）", "Official UK statistics (ONS)"),
    "4-1": ("医学論文・臨床試験の検索", "Search medical papers & clinical trials"),
    "4-2": ("遺伝子と病気の関係データ", "Gene–disease relationship data"),
    "4-3": ("医学文献・薬・公衆衛生データ", "Medical literature, drugs & public health data"),
    "4-4": ("日本の薬の承認情報など", "Japanese drug approval information"),
    "4-5": ("自分の健康記録・ウェアラブル連携（要注意）", "Your own health records & wearables (caution)"),
    "4-6": ("症状チェック・受診科の目安（要注意）", "Symptom checking & care guidance (caution)"),
}

# 接続先URLが単一で明確なものだけ。instant=認証不要、oauth=ログインだけ必要。
CONNECT = {  # id: (entry_level, connect_url)
    "1-3": ("instant", "https://api.plateauview.mlit.go.jp/mcp"),
    "1-15": ("instant", "https://japan-parliament.caseyjhand.com/mcp"),
    "1-16": ("instant", "https://seiji-db.jp/mcp"),
    "2-2": ("instant", "https://mcp.ecmwf.int"),
    "2-7": ("instant", "https://wd-mcp.wmcloud.org/mcp/"),
    "2-8": ("instant", "https://enterprise.wikimedia.com/mcp"),
    "3-2": ("instant", "https://worldbank.caseyjhand.com/mcp"),
    "3-4": ("instant", "https://eurostat.caseyjhand.com/mcp"),
    "3-6": ("instant", "https://un-sdg-indicators.caseyjhand.com/mcp"),
    "3-9": ("instant", "https://global-statistics.caseyjhand.com/mcp"),
    "3-10": ("instant", "https://monit.ly/api/mcp"),
    "3-11": ("instant", "https://mcp.us-public-data.org/mcp"),
    "1-22": ("oauth", "https://mcp-beta.calil.jp/mcp"),
    "2-5": ("oauth", "https://mcp.openalex.org/mcp"),
    "2-12": ("oauth", "https://mcp.mapbox.com/mcp"),
}

VERIFIED = {"1-3", "2-7"}  # 2026-12-27 実接続確認済み (PLATEAU / Wikidata)
VERIFIED_AT = "2026-12-27"
# リポジトリURLは確認できたものだけを入れる。未確認なら空文字のままにする。
VERIFIED_REPO_URL = {}

# 個人運営と読み取れるものだけ individual。複数サーバのまとめ項目や
# 運営主体がはっきりしないものは third_party に寄せる。
INDIVIDUAL = {
    "1-7", "1-9", "1-12", "1-13", "1-14", "1-15", "1-21", "1-24",
    "3-2", "3-3", "3-4", "3-5", "3-6", "3-7", "3-9", "3-11", "3-12", "3-13",
}
# 注釈全体が公式提供と読み取れるまとめ項目。4-1 は Anthropic ホストであり
# データ機関自身の公式ではないため third_party のままにする。
OFFICIAL_GROUPS = {"4-2"}

# 更新・送信・ジョブ投入・抽出依頼・個人記録への接続がありうるもの。
# ここにないものは、注釈上「検索・取得・参照」だけが示されているため read_only。
# まとめ項目で中身の操作範囲を一括確認できないものも write_possible に寄せる。
WRITE_POSSIBLE = {
    "1-9", "1-10", "1-19", "2-1", "2-12", "2-13", "2-14", "2-15",
    "3-1", "3-11", "3-12", "3-13", "3-14", "4-3", "4-4", "4-5", "4-6",
}

PRIVACY_DEFAULT = (
    "名前や住所などの個人情報は入力しないでください。",
    "Do not enter personal information such as your name or address.",
)
PRIVACY_LOCATION = (
    "現在地や自宅の住所など、個人が分かる場所は入力しないでください。",
    "Do not enter places that identify you, such as your current location or home address.",
)
PRIVACY_MEDICAL = (
    "名前や病歴など、個人が分かる健康情報は入力しないでください。",
    "Do not enter health information that identifies you, such as your name or medical history.",
)
PRIVACY_BY_ID = {
    # 場所・経路・天気など、位置を入れたくなるもの
    **{i: PRIVACY_LOCATION for i in (
        "1-1", "1-2", "1-3", "1-6", "1-11", "1-21", "1-23", "1-24",
        "2-1", "2-2", "2-9", "2-11", "2-12", "2-13", "2-15",
    )},
    # 医療・健康
    **{i: PRIVACY_MEDICAL for i in ("4-1", "4-2", "4-3", "4-4")},
    "4-5": (
        "健康記録を接続する前に、保存先と送り先を確認してください。",
        "Before connecting health records, check where they are stored and sent.",
    ),
    "4-6": (
        "症状や病歴は送信されます。緊急の判断には使わないでください。",
        "Symptoms and medical history will be sent. Do not use this for emergency decisions.",
    ),
    "3-13": (
        "個人や世帯が分かる情報は入力しないでください。",
        "Do not enter information that identifies a person or household.",
    ),
}

STARTER_JA = ("この公開データ（{url}）につないでください。"
              "接続できたら、これで何ができるかを一般の人にも分かる言葉で3〜5個の選択肢にして提案してください。"
              "そのあと、番号で選べるようにしてください。")
STARTER_EN = ("Please connect to this public data source ({url}). "
              "Once connected, suggest 3–5 things I can do with it, in plain words anyone can understand, "
              "as numbered choices I can pick from.")


def main():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    counts = {}
    for item in data["items"]:
        ja, en = PLAIN.get(item["id"], (item["title"], item["title"]))
        item["plain_title"] = ja
        item["plain_title_en"] = en
        level, url = CONNECT.get(item["id"], ("setup", ""))
        item["entry_level"] = level
        item["connect_url"] = url
        if item["id"] in VERIFIED:
            item["muse_status"] = "verified"
        elif level in ("instant", "oauth"):
            item["muse_status"] = "likely"
        else:
            item["muse_status"] = "untested"
        item["starter_prompts"] = (
            {"ja": STARTER_JA.format(url=url), "en": STARTER_EN.format(url=url)}
            if url else {"ja": "", "en": ""}
        )
        kind = item.get("kind", "")
        if item["id"] in INDIVIDUAL:
            item["provider_type"] = "individual"
        elif kind.startswith("公式") or kind.startswith("準公式") or item["id"] in OFFICIAL_GROUPS:
            item["provider_type"] = "official"
        else:
            item["provider_type"] = "third_party"
        item["access_scope"] = (
            "write_possible" if item["id"] in WRITE_POSSIBLE else "read_only"
        )
        notice_ja, notice_en = PRIVACY_BY_ID.get(item["id"], PRIVACY_DEFAULT)
        item["privacy_notice"] = notice_ja
        item["privacy_notice_en"] = notice_en
        if item["id"] in VERIFIED:
            item["verified_at"] = VERIFIED_AT
            item["verified_endpoint"] = url
            item["verified_repo_url"] = VERIFIED_REPO_URL.get(item["id"], "")
            item["recheck_required"] = False
        else:
            item["verified_at"] = ""
            item["verified_endpoint"] = ""
            item["verified_repo_url"] = ""
            item["recheck_required"] = True
        counts[level] = counts.get(level, 0) + 1
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(data['items'])} items enriched: {counts}")


if __name__ == "__main__":
    main()
