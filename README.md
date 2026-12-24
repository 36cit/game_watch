
# game_watch

オンラインゲームにおける通信品質と描画性能を監視するROS 2パッケージです。

TCP接続時間やフレームレートを測定・集計し、ゲーム中のラグやカクつきの原因を調べるときに使えます。

通信品質を監視する `lag_node` と、描画性能を監視する `frame_node` の2つのノードで構成されています。

## 動作環境

- Ubuntu 24.04
- ROS 2 Jazzy Jalisco
- Python 3.12

## インストール

```bash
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

各測定値が設定した閾値を超えていないかを判定します。

### 使い方

```bash
$ ros2 run game_watch lag_node
```

接続先を指定する場合は、以下のように実行します。

```bash
$ ros2 run game_watch lag_node --ros-args -p host:=example.com -p port:=80
```

別のターミナルで測定結果を確認します。

```bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic echo /lag/rtt
```

### パブリッシュするトピック

| トピック名 | メッセージ型 | 内容 |
|---|---|---|
| `/lag/rtt` | `std_msgs/msg/Float32` | 平均TCP接続時間(ms) |
| `/lag/jitter` | `std_msgs/msg/Float32` | 接続時間の変動(ms) |
| `/lag/loss` | `std_msgs/msg/Float32` | 接続失敗率(%) |
| `/lag/alert` | `std_msgs/msg/Bool` | 通信状態の異常の有無 |

### サービス

| サービス名 | サービス型 | 内容 |
|---|---|---|
| `/lag/diagnose` | `std_srvs/srv/Trigger` | 現在の通信状態を診断する |

以下のコマンドで診断結果を取得できます。

```bash
$ ros2 service call /lag/diagnose std_srvs/srv/Trigger "{}"
```

通信状態が正常な場合は `success` が `true` となり、`message` に `good` が返ります。異常がある場合は、その内容が返ります。

### パラメータ

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `host` | example.com | 接続先のホスト名 |
| `port` | 80 | 接続先のポート番号 |
| `period` | 1.0 | 測定周期(秒) |
| `window` | 20 | 集計する測定回数 |
| `max_rtt` | 100.0 | 平均接続時間の上限(ms) |
| `max_jitter` | 30.0 | ジッターの上限(ms) |
| `max_loss` | 5.0 | 接続失敗率の上限(%) |

## frame_node

フレーム時間を記録したログファイルを読み込み、平均FPS、1% Low FPS、フレーム時間のスパイク数を計算するノードです。

平均FPSが設定した閾値を下回った場合に異常を通知します。

### 使い方

フレーム時間をミリ秒単位で1行ずつ記録したファイルを用意します。

以下は動作確認用のログファイルを作成する例です。

```bash
$ printf '16.67\n16.67\n16.67\n33.33\n16.67\n' > frametimes.log
```

ノードを起動します。

```bash
$ ros2 run game_watch frame_node --ros-args -p path:=frametimes.log
```

別のターミナルで平均FPSを確認します。

```bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic echo /frame/fps
```

### パブリッシュするトピック

| トピック名 | メッセージ型 | 内容 |
|---|---|---|
| `/frame/fps` | `std_msgs/msg/Float32` | 平均FPS |
| `/frame/fps_low1` | `std_msgs/msg/Float32` | 1% Low FPS |
| `/frame/spikes` | `std_msgs/msg/Int32` | フレーム時間のスパイク数 |
| `/frame/alert` | `std_msgs/msg/Bool` | FPS低下の有無 |

### パラメータ

| パラメータ | 既定値 | 説明 |
|---|---|---|
| `path` | frametimes.log | ログファイルのパス |
| `period` | 1.0 | 更新周期(秒) |
| `window` | 600 | 集計するフレーム数 |
| `min_fps` | 30.0 | 平均FPSの下限 |

## 注意事項

- TCP接続時間はゲーム内で表示されるPingとは異なります。
- 接続失敗率は実際のパケットロス率とは異なります。
- ゲームから直接フレーム時間を取得する機能はありません。別途ログファイルを用意する必要があります。
- どちらのノードもトピックのサブスクライブは行いません。

## テスト

```bash
$ cd ~/ros2_ws
$ colcon test --packages-select game_watch
$ colcon test-result --verbose
```

GitHub Actionsで、pushのたびにビルドとテストが自動実行されます。

## ライセンス・謝辞

- © 2026 Naoki Kidoguchi
- 本パッケージの自作コードは、3条項BSDライセンスの下、再頒布および使用が許可されます。詳細は [LICENSE](LICENSE) を参照してください。
