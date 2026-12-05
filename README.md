# crawler-robot

レスキューロボコン 2026 に向けて作っている **100 kg 級のゴムクローラーロボット** のハードウェア開発記録。
設計・部品・試験の結果と、やったことの記録をここにまとめていく。

ほかの作った物：**[作った物の一覧](https://yamanakarobotix.github.io/)**
操作・監視のソフト：Robot Hub（[紹介](https://yamanakarobotix.github.io/robot-hub.html)）・回路：[robot-circuits](https://github.com/YamanakaRobotix/robot-circuits)・作り方のノート：[robot-mecha-knowledge](https://github.com/YamanakaRobotix/robot-mecha-knowledge)

## 仕様（目標）

| 項目 | 値 | 状態 |
|---|---|---|
| 重さ | 100 kg 級 | 設計中 |
| 移動 | ゴムクローラー × 2（左右独立のスキッドステア） | 設計中 |
| 電源 | 48 V（リチウムイオン 13S、満充電 54.6 V） | 設計中 |
| モーター | Eaglepower LA8308（KV90・極対数 20・連続 22 A）× 2 | 1 台を試験中 |
| モーターの駆動 | Flipsky VESC 6.7 mini pro（60 V・70 A）× 2 | 1 台を試験中 |
| 減速機 | 自作サイクロイド減速機 23:1 × 2 | 設計中 |
| 駆動スプロケット | 直径 200 mm（仮） | 予定 |
| 最高速度（計算） | 無負荷 約 2.0 m/s、実際は 1.5 m/s 前後 | [駆動系の計算](設計/駆動系.md) |
| センサー | LiDAR（YDLIDAR X4PRO）・カメラ・IMU（BNO055）・角度センサー（AS5047P） | 予定 |
| 作業機構 | 6 軸アーム＋グリッパー、射出機構（放水・ボール） | 予定 |
| 非常停止 | 物理スイッチで電源を切る | 予定 |

## 中身

| フォルダー | 中身 |
|---|---|
| [開発記録/](開発記録/) | 日付ごとの記録（やったこと・分かったこと・次）。**いちばん大事** |
| [設計/](設計/) | 駆動系の計算・電源・減速機・フレーム |
| [部品/](部品/) | 部品表（型番・数・買った所・値段・状態） |
| [試験/](試験/) | 試験の手順と結果（モーター・電源・走行） |
| [img/](img/) | 写真・図 |

## 記録の書き方

1. `開発記録/` に `YYYY-MM-DD_題名.md` を作る（[ひな形](開発記録/_ひな形.md) をコピー）
2. 部品を買った・変えたら [部品/部品表.md](部品/部品表.md) を直す
3. 写真は `img/YYYY-MM-DD_何の写真.jpg`、記録から `![説明](../img/ファイル名.jpg)`

スマホから：GitHub のアプリでフォルダーを開いて「Add file → Create new file」、写真は「Upload files」。

## 進み具合

- [x] VESC を USB で読む・回す（Robot Hub から）
- [x] LA8308 を 1 台、走行の指令に合わせて回す（固定せずに）
- [ ] 減速機の試作
- [ ] 角度センサー（AS5047P）で動き出しをなめらかに
- [ ] 電源基板（[robot-circuits](https://github.com/YamanakaRobotix/robot-circuits) の power_48v）
- [ ] 片側の駆動系をフレームに組む → 左右 → 走行試験
