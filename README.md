# Multilingual Receipt Scanner, Bill Splitter & Savings Tracker

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/SQLite-Local%20DB-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Azure OpenAI](https://img.shields.io/badge/Azure%20OpenAI-Vision%20%26%20LLM-0078D4)](https://azure.microsoft.com/)

**日本語 / English**
AIを活用したレシート読取・明細単位の割り勘計算・積立履歴管理をひとつにまとめたマルチ言語（日本語 / English / Tiếng Việt）Streamlitアプリケーションです。
A multi-language (JA / EN / VI) Streamlit application combining AI-assisted receipt extraction, item-level bill splitting, live currency conversion, and savings tracking.

## ✨ 主な機能 / Key Features

1. **AIレシート読取・編集保存 / AI Receipt Extraction & Editing**
   - レシート画像（PNG / JPG / JPEG）をアップロードし、店舗名・日付・合計・税額・通貨・明細を抽出
   - 抽出結果をテーブル上で確認・修正してから SQLite に保存
2. **明細別割り勘・言語連動通貨換算 / Item-Level Bill Splitter & Currency Conversion**
   - 商品（明細）ごとに負担メンバーを柔軟に選択し、立替人ベースで送金まとめを算出
   - 選択言語（`ja` → `JPY`、`en` → `USD`、`vi` → `VND`）に応じたリアルタイム為替換算に対応（キャッシュ＋手動更新ボタン付き）
3. **積立管理・履歴操作 / Savings & History Management**
   - 累計支出・累計積立の集計、目的別（予備資金・長期積立・学習資金など）の積立記録
   - 個別レコード削除、および確認チェック付きの全履歴リセットに対応

## 🗂️ プロジェクト構成 / Project Structure

```text
.
├── app.py           # Streamlit UI, 多言語切替, 通貨換算, DB操作
├── extractor.py     # Azure OpenAI によるレシート構造化抽出モジュール
├── splitter.py      # 割り勘残高計算・送金簡略化ロジック
├── requirements.txt # 依存パッケージ一覧
├── .gitignore       # DB・キャッシュ・環境設定の除外ルール
└── README.md        # プロジェクト説明資料
```

## 🚀 セットアップと起動方法 / Setup & Run

```bash
git clone https://github.com/ttc2550sr0002-debug/multilingual-receipt-splitter-savings.git
cd multilingual-receipt-splitter-savings
pip install -r requirements.txt
streamlit run app.py
```

### サイドバー設定 / Sidebar Configuration
- **Endpoint / API Key / API Version / Model Name**: ご自身の Azure OpenAI 認証情報を入力してください。
- **Members**: カンマ区切りで割り勘対象メンバーを入力します。

## 🔒 セキュリティ・運用上の注意 / Security & Operational Notes
- 本リポジトリではローカルDB（`*.db`）や秘密鍵を Git 管理対象から除外しています。
- 外部為替APIに接続できない環境では、安全なフォールバックレートを用いて計算を継続します。
## 🖼️ 画面イメージ / Screenshots

![Screen 01](assets/screen_01.png)
![Screen 02](assets/screen_02.png)
![Screen 03](assets/screen_03.png)
![Screen 04](assets/screen_04.png)
![Screen 05](assets/screen_05.png)
![Screen 06](assets/screen_06.png)
![Screen 07](assets/screen_07.png)
![Screen 08](assets/screen_08.png)
![Screen 09](assets/screen_09.png)

## 🚀 セットアップと起動方法 / Setup & Run

```bash
git clone https://github.com/ttc2550sr0002-debug/multilingual-receipt-splitter-savings.git
cd multilingual-receipt-splitter-savings
pip install -r requirements.txt
streamlit run app.py
```

### サイドバー設定 / Sidebar Configuration
- **Endpoint / API Key / API Version / Model Name**: ご自身の Azure OpenAI 認証情報を入力してください。
- **Members**: カンマ区切りで割り勘対象メンバーを入力します。

## 🔒 セキュリティ・運用上の注意 / Security & Operational Notes
- 本リポジトリではローカルDB（`*.db`）や秘密鍵を Git 管理対象から除外しています。
- 外部為替APIに接続できない環境では、安全なフォールバックレートを用いて計算を継続します。
