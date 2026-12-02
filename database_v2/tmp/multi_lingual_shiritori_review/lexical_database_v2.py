"""Read JMdict entries as structured lexical records for Version 2.0."""

from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

from shiritori_v1 import katakana_to_hiragana


@dataclass(frozen=True) #単語の「意味・語義（sense）」を表すクラス
class LexicalSense:
    """Part-of-speech tags and English glosses for one JMdict sense."""

    part_of_speech: tuple[str, ...] #属性
    english_glosses: tuple[str, ...]


@dataclass(frozen=True) #frozen=True は、作成後に属性を変更できないようにする設定; データの誤変更を防ぐのに役立つ
class LexicalEntry: #辞書に登録されている1つの語彙エントリーを表す
    """A searchable JMdict entry with its written forms and senses."""

    sequence_id: str #JMdict内のエントリーID
    written_forms: tuple[str, ...] #辞書に登録されている語彙の表記（漢字や仮名など）を格納するタプル
    readings: tuple[str, ...] #語彙の読み方を格納するタプル
    senses: tuple[LexicalSense, ...] #語彙の意味・語義を格納するタプル

# 1つのエントリーが複数の表記、読み、語義を持てる

def load_lexical_database( #XML形式の辞書データをPythonの語彙データに変換する処理
    xml_path: str | Path = "data/JMdict_e.xml",
) -> list[LexicalEntry]:
    """Load JMdict entries while retaining readings, forms, POS tags, and glosses."""
    root = ET.parse(xml_path).getroot() ##XMLファイルを読み込み、ルート要素を取得している
    entries: list[LexicalEntry] = []

    for element in root.findall("entry"):
        sequence = element.findtext("ent_seq", default="")
        written_forms = tuple( #現在の辞書エントリーから、漢字などの表記形を取り出し、空白を除いて、タプルにまとめる
            form.text.strip()
            for form in element.findall("k_ele/keb")#"k_ele/keb" は、k_ele の中の keb を探すという意味
            if form.text and form.text.strip() #form.text: findall() が見つけた keb 要素のテキストを取得する
        )
        """これは、空のデータを除外するための条件。
                - form.text が存在するか
                - .strip() した後も文字が残っているか"""
        
        #generator expression（ジェネレーター式）:「対象を順番に取り出し、条件に合うものだけ処理する」という構文
        readings = tuple(
            reading.text.strip()#それぞれの読み方のテキストを取得し、前後の空白を除く
            for reading in element.findall("r_ele/reb")#findall() は、条件に一致する要素をリストとして返すメソッド
            if reading.text and reading.text.strip()
        )



        """現在の entry に含まれるすべての sense 要素を取り出し、
        それぞれを LexicalSense オブジェクトに変換して、
        タプルにまとめている"""
        senses = tuple( #現在の語義（sense）に含まれる品詞情報を取り出し、重複を除いてタプルにする
            LexicalSense(
                part_of_speech=tuple(
                    dict.fromkeys(
                        pos.text.strip()
                        for pos in sense.findall("pos")#現在の sense の中から、pos 要素をすべて探す
                        if pos.text and pos.text.strip()
                    )
                ),
                english_glosses=tuple(
                    dict.fromkeys(
                        gloss.text.strip()
                        for gloss in sense.findall("gloss")#sense の中から、意味の説明にあたる gloss 要素をすべて探す
                        if gloss.text
                        and gloss.text.strip()
                        and gloss.get(
                            "{http://www.w3.org/XML/1998/namespace}lang", "eng"
                        )#XMLの属性（attribute）から、言語情報を取得している
                        == "eng"#条件が True (英語)の場合だけ、その語義を残す
                        #xml:lang="eng" → 英語として採用/ 言語属性がない → "eng" とみなして採用/ xml:lang="dut" など → 英語ではないので除外
                    )
                ),
            )
            for sense in element.findall("sense")
        )

        entries.append(
            LexicalEntry(
                sequence_id=sequence,
                written_forms=written_forms,
                readings=readings,
                senses=senses,
            )
        )

    return entries


def search_entries(entries: list[LexicalEntry], query: str) -> list[LexicalEntry]:
    """Find entries whose written form or reading exactly matches the query.
    入力された文字列に一致するエントリーを検索する"""
    written_query = query.strip()
    normalized_query = katakana_to_hiragana(written_query)
    if not normalized_query:
        return []

    return [
        entry
        for entry in entries
        if written_query in entry.written_forms
        or any(
            katakana_to_hiragana(reading) == normalized_query
            for reading in entry.readings
        )
    ]
