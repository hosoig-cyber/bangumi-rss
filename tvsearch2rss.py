import requests
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET
from datetime import datetime
from collections import defaultdict
import json
import time
import os

# =========================
# 共通設定
# =========================

API_URL = "https://bangumi.org/fetch_search_content/"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "ja",
    "Referer": "https://bangumi.org/"
}

# スカパー系除外
SKIP_STATIONS = [
    "AT-X",
    "AT－X"
    "ナショジオ",
    "スーパー!ドラマ",
    "キッズステーション",
    "BS釣りビジョン",
    "J SPORTS",
    "ディスカバリー",
    "スカパー",
    "スカイA",
    "BS11イレブン",
    "V☆パラダイス",
#    "TBS1",
    "ＢＳフジ４Ｋ",
    "TBSチャンネル2",
    "TOKYO MX1",
    "tvk1",
    "フジテレビONE",
    "ＢＳ朝日　４Ｋ",
    "フジテレビTWO",
    "ＢＳ日テレ　４Ｋ",
    "ＮＨＫ　ＢＳＰ４Ｋ",
    "TBSチャンネル1",
    "チャンネル銀河",
    "WOWOWプラス",
    "WOWOWシネマ",
    "日本映画専門ch",
    "WOWOWプライム",
    "ディズニーch",
    "映画・chNECO",
    "衛星劇場",
    "ムービープラス",
    "ディズニージュニア",
    "エムオン!",
    "スペースシャワーTV",
    "ゴルフネットワーク",
    "テレ玉1",
    "チバテレ1",
    "ホームドラマCH",
    "東映チャンネル",
    "ＢＳテレ東４Ｋ",
    "フジテレビNEXT",
    "WOWOWライブ",
    "CNNj",
    "スポーツライブ＋",
    "スカチャン1",
    "日テレジータス",
    "ファミリー劇場",
    "ザ・シネマ",
    "ＢＳ-ＴＢＳ　４Ｋ",
    "ミステリーチャンネル",
    "アクションチャンネル",
    "テレ朝チャンネル2",
    "テレ朝チャンネル1",
    "ＮＨＫ　ＢＳ８Ｋ",
    "時代劇専門ch",
    "ミュージック・エア",
    "BSアニマックス",
    "Mnet",
    "ＭＯＮＤＯ　ＴＶ",
    "LaLaTV",
    "GAORA SPORTS",
    "日テレプラス",
    "MTV",
    "Dlife",
    "ナショジオ",
    "アニマルプラネット",
    "ヒストリーチャンネル",
    "メ〜テレNEXT",
    "グリーンチャンネル",
    "MusicJapan",
    "日本映画専門ｃｈ",
    "時代劇専門ｃｈ",
    "KBS　World"
]

# =========================
# RSS ルール（★ここを編集）
# =========================

RSS_RULES = {

#    "new_anime": {
#        "queries": ["🈟","第1話"],          # OR条件
#        "genres": {"アニメ／特撮"},
#        "exclude_titles": ["総集編"],
#        "rss_file": "01_01new_anime.xml",
#    },
#    "new_drama": {
#        "queries": ["🈟","第1話"],          # OR条件
#        "genres": {"ドラマ"},
#        "exclude_titles": ["中国","韓"],
#        "rss_file": "01_02new_drama.xml",
#    },
#    "new_variety": {
#        "queries": ["🈟"],          # OR条件
#        "genres": {"バラエティ","映画","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
#        "exclude_titles": [],
#        "rss_file": "01_03new_variety.xml",
#A    },
    "tv_movie": {
        "queries": ["🈙","映画","レターボックスサイズ"],          # OR条件
        "genres": {"映画"},
        "exclude_titles": ["🈞","BS10プレミアム"],
        "rss_file": "01_04tv_movie.xml",
    },
    ## 番組指定
    "tv_life": {
        "queries": ["これ、かっこイイぜ","人と暮らしと、台所","タサン志麻"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": [],
        "rss_file": "02_01tv_life.xml",
    },
    "tv_nhk": {
        "queries": ["魔改造の夜","バス乗り継ぎ旅W","素っ頓狂な夜","糸井重里","みうらじゅん","バックパッカー世界さすらいメシ","植物男子","いとうせいこう","寄生番組","チョイ住み","バス旅W","プロ野球順位予想"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["新TV見仏記","ボタニカルを愛でたい","3ヵ月でマスターする"],
        "rss_file": "02_02tv_nhk.xml",
    },
    
    ## スポーツ
    "tv_suports": {
        "queries": ["バスケットボール","女子バレー","ラグビー","Bリーグ","女子マラソン","女子駅伝","バレー女子","陸上","マラソン女子","群馬グリーンウイングス","UFC"],          # OR条件
        "genres": {"バラエティ","情報／ワイドショー","ドキュメンタリー／教養","スポーツ"},
        "exclude_titles": ["バスケ魂","プライムニュース","S☆1","Going","And　One"],
        "rss_file": "03_01tv_suports.xml",
    },
    
    
    ## 個別人物
    
    "tv_ariyoshi": {
        "queries": ["有吉弘行"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["再放送","櫻井・有吉THE夜会","有吉のお金発見","ぶらサタ・タカトシ","有吉ゼミ","有吉の壁"],
        "rss_file": "04_01tv_ari.xml",
    },
    "tv_westland": {
        "queries": ["ウエストランド"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["再放送","KAWAIIってして","耳の穴かっぽじって","冠モナキ"],
        "rss_file": "04_02tv_westland.xml",
    },
    "tv_kudokan": {
        "queries": ["宮藤官九郎"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": [],
        "rss_file": "04_03tv_kudokan.xml",
    },
    "tv_arita": {
        "queries": ["有田哲平"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["ナゾトレ","コスられない街","くりぃむ雑学","ミラクル9"],
        "rss_file": "04_05tv_arita.xml",
    },
    "tv_sansiro": {
        "queries": ["三四郎"],          # OR条件
        "genres": {"バラエティ""情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育"},
        "exclude_titles": ["漢字ふむふむ"],
        "rss_file": "04_05tv_sansiro.xml",
    },
     "tv_nights": {
        "queries": ["ナイツ"],          # OR条件
        "genres": {"バラエティ"},
        "exclude_titles": ["カイモノラボ",],
        "rss_file": "04_06tv_nights.xml",
    },
     "tv_audry": {
        "queries": ["オードリー","若林正恭"],          # OR条件
        "genres": {"バラエティ","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["ソレダメ","スクール革命","ベスコングルメ","アンパラレルド","知らない街で自腹","綾小路きみまろTV","ネプリーグ","サタプラ","いくらかわかる金","字幕"],
        "rss_file": "04_07tv_audry.xml",
    },
     "tv_tokyo03": {
        "queries": ["東京03"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["ノンストップ"],
        "rss_file": "04_08tv_tokyo03.xml",
    },
     "tv_sakuma": {
        "queries": ["佐久間宣行"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["テレ東批評"],
        "rss_file": "04_09tv_sakuma.xml",
    },
     "tv_oota": {
        "queries": ["太田光","爆チュー問題"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["サンデー・ジャポン","バズ英語","太田光代","デララバ"],
        "rss_file": "04_10tv_oota.xml",
    },
      "tv_kisitakano": {
        "queries": ["きしたかの"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["バナナサンド"],
        "rss_file": "04_11tv_kisitakano.xml",
    },
      "tv_hinata": {
        "queries": ["日向坂46"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": [],
        "rss_file": "04_12tv_hinata.xml",
    },
    "tv_hinata_og": {
        "queries": ["佐々木久美","加藤史帆","斉藤京子","佐々木美鈴","影山優佳","丹生明里","松田好花","渡邉美穂","濱岸ひより","富田鈴花","宮田愛萌","高本彩花","河田陽菜"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["ウェル美","シネマアディクト","シネクラ","推しエンタTV","土曜は寅さん"],
        "rss_file": "04_13tv_hinataog.xml",
    },
      "tv_evas": {
        "queries": ["エバース"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": [],
        "rss_file": "04_14tv_evas.xml",
    },
      "tv_kato": {
        "queries": ["加藤浩次"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["がっちりマンデー","ビジネスサバイブ"],
        "rss_file": "04_15tv_kato.xml",
    },
      "tv_timo": {
        "queries": ["ティモンディ","カナメストーン"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["ヴィクトリーグ"],
        "rss_file": "04_16tv_timo.xml",
    },
      "tv_dau": {
        "queries": ["蓮見翔","ダウ90000"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","情報／ワイドショー","ニュース／報道","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["プレバト","いたジャン"],
        "rss_file": "04_17tv_dau.xml",
    },
      "tv_sisonnu": {
        "queries": ["シソンヌ"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["有吉の壁","シソンヌ長谷川","何かオモシロいコトないの"],
        "rss_file": "04_18tv_sisonnu.xml",
    },
    "tv_sandwitch": {
        "queries": ["伊達みきお","富澤たけし"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["突破ファイル","帰れマンデー見っけ隊","バナナサンド","坂上どうぶつ王国","コロッケあがってます","ウワサのお客さま","月夜行路"],
        "rss_file": "04_19tv_sandwitch.xml",
    },
    "tv_sakuraog": {
        "queries": ["関有美子","小林由依","井上梨名","守屋茜","尾関梨香","渡邉理佐"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": [],
        "rss_file": "04_20tv_sakuraog.xml",
    },
    "tv_rainbow": {
        "queries": ["ジャンボたかお"],          # OR条件
        "genres": {"バラエティ","映画","ドラマ","ドキュメンタリー／教養","劇場／公演","趣味／教育","音楽","スポーツ"},
        "exclude_titles": ["アッコとジャンボ","沼にハマってきいてみた"],
        "rss_file": "04_21tv_rainbow.xml",
    },
    
}

# =========================
# ユーティリティ
# =========================

def now_rfc2822():
    return datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0900")

def is_skip_station(station):
    return any(k in station for k in SKIP_STATIONS)

def get_genres(li):
    raw = li.get("type_genre")
    if not raw:
        return set()
    try:
        return set(json.loads(raw))
    except Exception:
        return set()

def load_or_create_rss(rss_file, title):
    if os.path.exists(rss_file):
        tree = ET.parse(rss_file)
        rss = tree.getroot()
        channel = rss.find("channel")
        existing = {
            item.findtext("guid")
            for item in channel.findall("item")
            if item.find("guid") is not None
        }
        return tree, channel, existing
    else:
        rss = ET.Element("rss", version="2.0")
        channel = ET.SubElement(rss, "channel")
        ET.SubElement(channel, "title").text = title
        ET.SubElement(channel, "link").text = "https://bangumi.org/"
        ET.SubElement(channel, "description").text = title
        ET.SubElement(channel, "lastBuildDate").text = now_rfc2822()
        tree = ET.ElementTree(rss)
        return tree, channel, set()

# =========================
# メイン処理（ルールごと）
# =========================

for rule_name, rule in RSS_RULES.items():
    print(f"\n=== 処理開始: {rule_name} ===")

    tree, channel, existing_guids = load_or_create_rss(
        rule["rss_file"],
        f"bangumi.org RSS: {rule_name}"
    )

    hit_map = defaultdict(set)   # guid -> hit queries
    program_map = {}             # guid -> program info

    # --- OR検索 ---
    for query in rule["queries"]:
        print(f"検索語: {query}")

        try:
            res = requests.get(
                API_URL,
                params={"q": query, "type": "tv"},
                headers=HEADERS,
                timeout=30
            )
            res.raise_for_status()
        except Exception as e:
            print(f"通信失敗（スキップ）: {e}")
            continue

        soup = BeautifulSoup(res.text, "lxml")

        for li in soup.select("#tv-content li.block"):
            box = li.select_one(".box-2")
            if not box:
                continue

            ps = box.select("p.repletion")
            if len(ps) < 2:
                continue

            title = ps[0].get_text(strip=True)
            meta = ps[1].get_text(strip=True)

            if "　" in meta:
                datetime_text, station = meta.split("　", 1)
            else:
                datetime_text, station = meta, ""

            if is_skip_station(station):
                continue

            if any(x in title for x in rule["exclude_titles"]):
                continue

            genres = get_genres(li)
            if rule["genres"] and not (genres & rule["genres"]):
                continue

            link_tag = li.select_one("a[href^='/tv_events/']")
            if not link_tag:
                continue
            detail_url = "https://bangumi.org" + link_tag["href"]

            guid = f"{title}|{datetime_text}|{station}"

            hit_map[guid].add(query)

            if guid not in program_map:
                program_map[guid] = {
                    "title": title,
                    "datetime": datetime_text,
                    "station": station,
                    "genres": genres,
                    "detail_url": detail_url,
                }

        time.sleep(2)

    # --- RSS 出力 ---
    added = 0

    for guid, program in program_map.items():
        if guid in existing_guids:
            continue

        hit_text = " / ".join(sorted(hit_map[guid]))
        genre_text = " / ".join(sorted(program["genres"])) if program["genres"] else "不明"

        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = program["title"]
        ET.SubElement(item, "link").text = program["detail_url"]

        description = (
            f"{program['station']} : "
            f"{program['datetime']}"
            f" 【{genre_text}】 "
            f"key：{hit_text}\n"
#            f"{program['detail_url']}"
        )

        ET.SubElement(item, "description").text = description
        ET.SubElement(item, "pubDate").text = now_rfc2822()
        ET.SubElement(item, "guid").text = guid

        existing_guids.add(guid)
        added += 1

    tree.write(rule["rss_file"], encoding="utf-8", xml_declaration=True)
    print(f"{rule['rss_file']} 追加件数: {added}")

print("\n=== 全処理完了 ===")

# =========================
# GitHub へ自動 push（任意）
# =========================

import subprocess

def git_push():
    try:
        subprocess.run(["git", "add", "."], check=True)
        # 変更がない場合は commit が失敗するので check=False
        subprocess.run(
            ["git", "commit", "-m", "update rss"],
            check=False
        )
        subprocess.run(["git", "push"], check=True)
        print("✅ GitHub に push しました")
    except Exception as e:
        print("⚠ GitHub への push に失敗（RSS生成は成功）")
        print(e)

# 実行
git_push()
