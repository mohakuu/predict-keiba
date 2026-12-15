# predict-keiba

netkeiba.com の過去レース結果を Web スクレイピングで集め、ニューラルネットワーク (Keras) で
**1着になる馬番** を予測する競馬予想プログラムです。
データ取得 → 前処理 → 学習 → 的中率・回収率の評価までを Python / Jupyter Notebook で行います。

> 発表資料 `web_scraping.ipynb` に、スクレイピングの基礎から今回のプログラムの解説までまとまっています。

## 結果 (2010〜2020年のデータで学習したときの参考値)

| 項目 | 値 |
| --- | --- |
| 訓練データ / テストデータ | 33,028 / 8,257 レース |
| 特徴量の数 | 2,309 |
| 精度 (accuracy) | 7.1% |
| 回収率 (単勝, 予測確率 0.9 超のみ購入) | 75.7% |

## 動作環境

- Python 3.10 〜 3.13 (3.13 で動作確認済み)
- Google Chrome (`main.py` でのスクレイピング時のみ。ChromeDriver は Selenium が自動で用意します)

主なライブラリ (`requirements.txt` 参照)

| 用途 | ライブラリ |
| --- | --- |
| データ取得 | requests, beautifulsoup4, selenium 4 |
| データ処理 | pandas 2 以降 (3 でも動作確認済み), numpy 2 |
| 学習・評価 | tensorflow (Keras 3), scikit-learn, matplotlib |
| 実行環境 | JupyterLab |

## セットアップ

```bash
git clone https://github.com/mohakuu/predict-keiba.git
```

```bash
cd predict-keiba
```

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

Windows の場合は `.venv\Scripts\activate` で有効化します。

```bash
pip install -r requirements.txt
```

```bash
jupyter lab
```

## 使い方

処理は次の 4 ステップです。生成される CSV はすべて `csv/` 以下に出力されます。

```
main.py ──▶ create_dataset.ipynb ──▶ creata_result_data.ipynb ──▶ train.ipynb
(取得)       (前処理・特徴量作成)      (正解ラベル作成)               (学習・評価)
```

### 1. レースデータを取得する (`main.py`)

開始年と終了年を指定すると、その期間のレース結果を月ごとに取得します。

```bash
python main.py 2019 2020
```

- Selenium で netkeiba のレース検索画面を操作してレースページの URL を集め (`webscrape/scrapeurl.py`)、
  requests + BeautifulSoup で各ページからレース情報と出走馬情報を抜き出します (`webscrape/scrapedata.py`)。
- 出力: `csv/<年>/race_<月>.csv` (レース情報) と `csv/<年>/horse_<月>.csv` (出走馬ごとの成績)
- 現在の設定では検索条件の競馬場が `check_Jyo_05` (東京) のみです。対象を変える場合は
  `webscrape/scrapeurl.py` の `for i in range(5,6):` を変更してください (01〜10 が各競馬場)。
- サーバーに負荷をかけないよう、リクエストの間に待ち時間を入れています。

### 2. 学習用データセットを作る (`create_dataset.ipynb`)

1. 月別の CSV を結合して `csv/race.csv`, `csv/horse.csv` を作成
   (先頭セルの `start_year` / `end_year` で対象期間を指定。`end_year` の年は含まれません)
2. レース情報を整形: 障害か / 芝・ダート / 回り / 距離 / 天候 / 馬場状態 / 競馬場 などを数値化・one-hot 化
   → `csv/cleaned_race_data.csv`
3. 出走馬情報を整形: 着順・性別・年齢・タイム・馬体重 (増減) などを数値化 → `csv/cleaned_horse_data.csv`
4. 各馬の過去 5 走分の成績を横に結合 → `csv/past_horse_data.csv`
5. 1 レース分 (最大 18 頭) の馬データとレース情報を 1 行にまとめる → `csv/train_data.csv`

### 3. 正解ラベルを作る (`creata_result_data.ipynb`)

各レースの 1〜3 着の馬番を one-hot 化して `csv/result_data.csv` を作成します。

### 4. 学習と評価 (`train.ipynb`)

- `train_data.csv`, `result_data.csv`, `cleaned_race_data.csv` を **ノートブックと同じフォルダ** から読み込みます。
  `csv/` 内に作られたファイルをコピーするか、読み込みパスを `./csv/...` に書き換えてから実行してください。
- 全結合ニューラルネットワーク (Dense 2309 → 256 → 出力層 softmax, Dropout + BatchNormalization) を Adam で学習します。
- テストデータで予測確率が 0.9 を超えたレースだけ単勝を買ったと仮定し、的中率と回収率を表示します。
- 学習済みモデルは `model.weights.h5` (重み) と `and.json` (モデル構造) に保存されます。

## ディレクトリ構成

```
.
├── main.py                    # データ取得のエントリーポイント
├── webscrape/
│   ├── scrapeurl.py           # Selenium でレースページの URL を収集
│   └── scrapedata.py          # レースページを解析して CSV に保存
├── create_dataset.ipynb       # 前処理・特徴量作成
├── creata_result_data.ipynb   # 正解ラベル (着順の one-hot) 作成
├── train.ipynb                # 学習・評価
├── web_scraping.ipynb         # 発表資料 (スクレイピング入門〜本プログラムの解説)
├── csv/                       # 取得データ・生成データ (サンプルとして一部をコミット済み)
├── image/                     # 発表資料用の画像
├── hello_world.py, test.json, test.html  # 発表資料で使うサンプル
└── requirements.txt
```

## 2026年12月の環境アップデートで変えたこと

2020 年当時 (Python 3.6/3.7, pandas 1.x, Selenium 3, Keras 2) のコードを、現在のライブラリで動くように修正しました。
同梱のサンプル CSV で `create_dataset.ipynb` → `creata_result_data.ipynb` → `train.ipynb` が最後まで動くことを
Python 3.13 / pandas 3.1 / TensorFlow 2.22 (Keras 3.16) で確認しています。

| 対象 | 変更内容 |
| --- | --- |
| Selenium | `find_element_by_xxx(...)` → `find_element(By.XXX, ...)` (4.3 で旧 API が削除)。`chromedriver-binary` を廃止し Selenium Manager に任せる形に。headless オプションが渡っていなかったのを修正し、終了時に `driver.quit()` |
| pandas | 廃止された `DataFrame.append` を `pd.concat` / `df.loc[len(df)] = ...` に置き換え。`str.replace` に `regex=True` を明示。`get_dummies` は `dtype=int` で 0/1 を出力。非推奨の `inplace=True` を代入形式に。1〜3着の one-hot を合計する際に列がずれると NaN になる問題を修正 |
| Keras | `keras.layers.normalization` などの旧インポートを Keras 3 の形に。`input_dim` → `Input` 層。廃止された `predict_classes` / `predict_proba` → `predict` + `argmax`。重みファイルは `.weights.h5` |
| その他 | 正規表現を raw 文字列に (Python 3.12+ の警告対策)。ノートブックのカーネル指定を共通の `python3` に。壊れていたメタデータや文字化けしたコメントを修正。`requirements.txt` を追加 |

## 注意事項

- netkeiba のページ構造は 2020 年当時のものを前提にしています。サイト側の変更により、スクレイピング部分
  (`webscrape/`) は修正が必要になっている可能性があります (今回のアップデートでは実サイトへのアクセスは検証していません)。
- スクレイピングを行う際は、対象サイトの利用規約と `robots.txt` を確認し、アクセス間隔を十分に空けてください。
- 本プログラムの予測結果は学習・研究目的のものであり、的中や利益を保証するものではありません。
