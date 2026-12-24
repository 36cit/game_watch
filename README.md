
# game_watch

オンラインゲームにおける通信品質と描画性能を監視するROS 2パッケージです。

TCP接続時間やフレームレートを集計し、ゲーム中のラグやカクつきの原因を調べるときに使えます。

通信品質を監視する `lag_node` と、描画性能を監視する `frame_node` の2つのノードで構成されています。

## 動作環境

- Ubuntu 24.04
- ROS 2 Jazzy Jalisco
- Python 3.12

## インストール

ROS 2 Jazzyがインストールされている環境で、以下のコマンドを実行してください。

```
$ mkdir -p ~/ros2_ws/src
$ cd ~/ros2_ws/src
$ git clone https://github.com/36cit/game_watch.git
$ cd ~/ros2_ws
$ source /opt/ros/jazzy/setup.bash
$ rosdep install --from-paths src --ignore-src -r -y
$ colcon build --packages-select game_watch
$ source install/setup.bash
```

## lag_node

指定したホストへのTCP接続時間を測定し、直近の測定結果から平均接続時間、ジッター、接続失敗率を計算するノードです。

測定値が設定した閾値を超えた場合に異常を通知します。

### 使い方

```
$ ros2 run game_watch lag_node
```

接続先を指定する場合は、以下のように実行します。

```
$ ros2 run game_watch lag_node --ros-args -p host:=example.com -p port:=80
```

別のターミナルで測定結果を確認します。

```
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic echo /lag/rtt --once
data: 24.681978225708008
---
$ ros2 topic echo /lag/jitter --once
data: 5.568716049194336
---
$ ros2 topic echo /lag/loss --once
data: 0.0
---
$ ros2 topic echo /lag/alert --once
data: false
---
```

上記は実行結果の一例です。測定値は通信環境によって変化します。

### パブリッシュするトピック

| トピック名 | メッセージ型 | 内容 |
|---|---|---|
| `/lag/rtt` | `std_msgs/msg/Float32` | 平均TCP接続時間 (ms) |
| `/lag/jitter` | `std_msgs/msg/Float32` | 接続時間の変動 (ms) |
| `/lag/loss` | `std_msgs/msg/Float32` | 接続失敗率 (%) |
| `/lag/alert` | `std_msgs/msg/Bool` | 通信状態の異常の有無 |

### サービス

| サービス名 | サービス型 | 内容 |
|---|---|---|
| `/lag/diagnose` | `std_srvs/srv/Trigger` | 現在の通信状態を診断する |

以下のコマンドで診断結果を取得できます。

```
$ ros2 service call /lag/diagnose std_srvs/srv/Trigger "{}"
waiting for service to become available...
requester: making request: std_srvs.srv.Trigger_Request()

response:
std_srvs.srv.Trigger_Response(success=True, message='good')
```

通信状態が正常な場合は `success` が `true` となり、`message` に `good` が返ります。異常がある場合は `success` が `false` となります。

### パラメータ

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `host` | example.com | 接続先のホスト名 |
| `port` | 80 | 接続先のポート番号 |
| `period` | 1.0 | 測定周期 (秒) |
| `window` | 20 | 集計する測定回数 |
| `max_rtt` | 100.0 | 平均接続時間の上限 (ms) |
| `max_jitter` | 30.0 | ジッターの上限 (ms) |
| `max_loss` | 5.0 | 接続失敗率の上限 (%) |

## frame_node

フレーム時間を記録したログファイルを読み込み、平均FPS、1% Low FPS、フレーム時間のスパイク数を計算するノードです。

平均FPSが設定した閾値を下回った場合に異常を通知します。

### 使い方

フレーム時間をミリ秒単位で1行ずつ記録したログファイルを用意します。

以下は動作確認用のログファイルを作成する例です。

```
$ printf '16.67\n16.67\n16.67\n33.33\n16.67\n' > /tmp/frametimes.log
```

ノードを起動します。

```
$ ros2 run game_watch frame_node --ros-args -p path:=/tmp/frametimes.log
```

別のターミナルで測定結果を確認します。

```
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic echo /frame/fps --once
data: 49.994998931884766
---
$ ros2 topic echo /frame/fps_low1 --once
data: 30.003000259399414
---
$ ros2 topic echo /frame/spikes --once
data: 0
---
$ ros2 topic echo /frame/alert --once
data: false
---
```

### パブリッシュするトピック

| トピック名 | メッセージ型 | 内容 |
|---|---|---|
| `/frame/fps` | `std_msgs/msg/Float32` | 平均FPS |
| `/frame/fps_low1` | `std_msgs/msg/Float32` | 1% Low FPS |
| `/frame/spikes` | `std_msgs/msg/Int32` | フレーム時間のスパイク数 |
| `/frame/alert` | `std_msgs/msg/Bool` | FPS低下の有無 |

1% Low FPSは、フレーム時間が長い側の約1%のデータから算出したFPSです。フレーム時間のスパイクは、フレーム時間の中央値に相当する基準値の2倍を超えたものを数えます。

### パラメータ

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `path` | frametimes.log | ログファイルのパス |
| `period` | 1.0 | 更新周期 (秒) |
| `window` | 600 | 集計するフレーム数 |
| `min_fps` | 30.0 | 平均FPSの下限 |

### ログファイルについて

- フレーム時間はミリ秒単位で記録してください。
- 数値に変換できない行や0以下の値は集計から除外します。
- ログファイルが存在しない場合や有効なデータがない場合は、FPSとスパイク数に0を出力します。

## 注意事項

- TCP接続時間は、ゲーム内で表示されるPingとは異なります。
- TCP接続失敗率は、実際のパケットロス率とは異なります。
- ゲームから直接フレーム時間を取得する機能はありません。別途ログファイルを用意する必要があります。
- `period` と `window` には正の値を指定してください。
- どちらのノードもトピックのサブスクライブは行いません。
- ノードを終了する場合は `Ctrl+C` を押してください。

## テスト

![test](https://github.com/36cit/game_watch/actions/workflows/test.yml/badge.svg)

以下のコマンドでテストを実行できます。

```
$ cd ~/ros2_ws
$ source /opt/ros/jazzy/setup.bash
$ colcon build --packages-select game_watch
$ source install/setup.bash
$ colcon test --packages-select game_watch
$ colcon test-result --verbose
```

以下の項目についてテストを行っています。

- 平均TCP接続時間、ジッター、接続失敗率の計算
- 通信状態の診断
- フレーム時間の読み込みと解析
- 平均FPS、1% Low FPS、スパイク数の計算
- TCP接続時間の測定
- ROS 2ノードの起動とトピック通信
- ROS 2のサービス通信
- コードの書式

通信テストではTCP接続時間の測定部分を固定値に置き換え、外部の通信環境に依存せずにROS 2の通信を確認しています。

GitHub Actionsで、pushおよびpull requestのたびにビルドとテストが自動実行されます。

## 生成AIの利用

本パッケージの開発では、ClaudeおよびChatGPTを、実装方法の検討、コードの作成・修正、テストコードの作成、READMEの作成補助に使用しました。

生成されたコードについては、内容の確認、動作確認およびテストを行いました。

## ライセンス・謝辞

- © 2026 Naoki Kidoguchi
- 本パッケージの自作コードは、3条項BSDライセンスの下、再頒布および使用が許可されます。詳細は [LICENSE](LICENSE) を参照してください。
- ROS 2のパッケージ作成時に生成された標準テストコードには、Apache License 2.0が適用されています。元の著作権表記を保持しています。
- ROS 2の開発者および関連ライブラリの開発者に感謝します。
