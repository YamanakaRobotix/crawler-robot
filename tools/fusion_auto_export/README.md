# Fusion の自動書き出し（AutoExport）

Fusion で**保存するたび**に、STEP と .f3d を `cad/` へ書き出すアドイン。書き出した物は、Robot Hub の自動バックアップ（10 分ごと）がこのリポジトリへ push する。
**まだ実物の Fusion では試していない**（2026-12-06。動かなかったら教えてほしい）。

## 入れ方（Windows・1 回だけ）

1. エクスプローラーで `\\wsl.localhost\Ubuntu-24.04\home\yamanakarobotix\crawler-robot\tools\fusion_auto_export` を開く
2. 中の `AutoExport` フォルダーを `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\` にコピーする
3. Fusion：ユーティリティ → アドイン（Shift+S）→ アドインのタブ → AutoExport → 「起動時に実行」に印 → 実行

## 書き出し先

既定は `\\wsl.localhost\Ubuntu-24.04\home\yamanakarobotix\crawler-robot\cad`（開発用デスクトップの WSL の中）。
ほかの PC で使うときは、Windows の環境変数 `FUSION_EXPORT_DIR` にフォルダーを入れる（その PC にこのリポジトリを clone して、その `cad`）。

## 動き

- ファイル名は設計の名前（「v12」のような版の番号は外す → 同じファイルを上書き。古い版は git の履歴に残る）
- 外部の部品を参照している設計は .f3d にできないので、STEP だけ
- 50 MB より大きい .f3d は残さない（GitHub に上げられない）
- 失敗しても保存のじゃまはしない（理由は Fusion のテキストコマンドの欄に出る）

**このリポジトリは公開**。`cad/` に入れた物は、だれでも見られる。
