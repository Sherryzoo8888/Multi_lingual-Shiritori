# day2
## Lexical Databaseとゲームをどう接続する？
Step 4：Lexical Databaseとゲームをどう接続する？

今のゲームは、辞書を set[str] として扱っている

- dictionary = {"ねこ", "いぬ", "さくら"}

- Lexical Databaseは LexicalEntry のリスト
````
entries = [  
    LexicalEntry(...),
    LexicalEntry(...),
    ]
````

まずは、Lexical Databaseから読みを取り出して、今までと同じ set[str] を作る方法が考えられる。
````
JMdict
  ↓
Lexical Database
  ↓
LexicalEntry のリスト
  ↓
読みを取り出す
  ↓
set[str] を作る
  ↓
既存の validate_word() で使う
````

こうすれば、既存の validate_word() や get_next_letter() を大きく変更せずに、新しい語彙データをゲームに接続できる。

Lexical Databaseは豊かな語彙情報を保持し、ゲーム側には必要な読みだけを渡す。

## 今日の設計結論
今のゲームは load_japanese_dictionary() が set[str] を返す設計になっている

一方、新しい Lexical Database は list[LexicalEntry] を返す: だから、間に**変換処理（adapter）**を置く必要がある

Lexical Databaseは語彙情報を提供するだけにして、ゲーム側が必要な読みを取り出して set[str] を作る
(理由は、Lexical Database がゲームのルールやゲーム専用のデータ形式に依存しないようにするため)


````
Lexical Database
    ↓ list[LexicalEntry]
Game
    ↓ readingsを取り出す
set[str]
    ↓
既存のvalidate_word()
````
この変換は、ゲーム側の load_japanese_dictionary() を置き換える形で実装できる。

つまり、既存のゲーム関数を大きく変更せず、辞書の読み込み元だけを新しい Lexical Database に差し替える方針。

今日の設計結論： Lexical Databaseは汎用的な語彙データを返し、ゲーム側が必要な形式に変換する。