
# game_watch

![test](https://github.com/36cit/game_watch/actions/workflows/test.yml/badge.svg)

オンラインゲームにおける通信品質と描画性能を監視するROS 2パッケージです。
通信遅延やフレームレートを数値化し、ゲーム中のラグやカクつきの原因を調べることを目的としています。

## 機能

本パッケージは2つのノードで構成されています。

### lag_node

- TCP接続時間の測定
- 平均通信遅延の計算
- ジッター（通信遅延の変動）の計算
- 接続失敗率の計算
- 閾値に基づく通信状態の異常検知
- サービスによる通信状態の診断

### frame_node

- 平均FPSの計算
- 1% Low FPSの計算
- フレーム時間のスパイク検出
- FPS低下の検知

## 動作環境

- Ubuntu 24.04 LTS
- ROS 2 Jazzy Jalisco
- Python 3.12

## インストール方法

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/36cit/game_watch.git
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select game_watch
source install/setup.bash
```

## 使用方法

### 通信品質の監視

```bash
ros2 run game_watch lag_node
```

監視対象のホストとポートを指定する場合：

```bash
ros2 run game_watch lag_node --ros-args -p host:=example.com -p port:=80
```

通信遅延を確認する場合：

```bash
ros2 topic echo /lag/rtt
```

通信状態を診断する場合：

```bash
ros2 service call /lag/diagnose std_srvs/srv/Trigger "{}"
```

### 描画性能の監視

フレーム時間をミリ秒単位で1行ずつ記録したログファイルを用意します。

```text
16.67
16.67
16.67
33.33
16.67
```

ログファイルを `frametimes.log` として保存し、以下を実行します。

```bash
ros2 run game_watch frame_node --ros-args -p path:=frametimes.log
```

平均FPSを確認する場合：

```bash
ros2 topic echo /frame/fps
```

## トピック一覧

| トピック | 型 | 内容 |
| --- | --- | --- |
| /lag/rtt | Float32 | 平均TCP接続時間（ms） |
| /lag/jitter | Float32 | 通信遅延の変動（ms） |
| /lag/loss | Float32 | 接続失敗率（%） |
| /lag/alert | Bool | 通信状態の異常検知 |
| /frame/fps | Float32 | 平均FPS |
| /frame/fps_low1 | Float32 | 1% Low FPS |
| /frame/spikes | Int32 | フレーム時間のスパイク数 |
| /frame/alert | Bool | FPS低下の検知 |

メッセージ型はすべて `std_msgs/msg` に含まれます。

## サービス一覧

| サービス | 型 | 内容 |
| --- | --- | --- |
| /lag/diagnose | std_srvs/srv/Trigger | 通信状態の診断 |

## パラメータ

### lag_node

| パラメータ | 初期値 | 内容 |
| --- | --- | --- |
| host | example.com | 監視対象のホスト |
| port | 80 | 接続先ポート |
| period | 1.0 | 測定周期（秒） |
| window | 20 | 統計計算に使用する測定数 |
| max_rtt | 100.0 | 通信遅延の閾値（ms） |
| max_jitter | 30.0 | ジッターの閾値（ms） |
| max_loss | 5.0 | 接続失敗率の閾値（%） |

### frame_node

| パラメータ | 初期値 | 内容 |
| --- | --- | --- |
| path | frametimes.log | ログファイルのパス |
| period | 1.0 | 更新周期（秒） |
| window | 600 | 統計計算に使用するフレーム数 |
| min_fps | 30.0 | FPSの下限値 |

## テスト

```bash
cd ~/ros2_ws
colcon test --packages-select game_watch
colcon test-result --verbose
```

## 注意事項

- 通信遅延はTCP接続に要する時間を測定したものであり、ゲーム内のPingとは異なります。
- 接続失敗率は実際のパケットロス率とは異なります。
- フレーム時間は外部のログファイルから取得します。本パッケージにはゲームから直接フレーム時間を取得する機能はありません。

## ライセンス

- BSD 3-Clause License
- 詳細は [LICENSE](LICENSE) を参照してください。
- Copyright (c) 2026 Naoki Kidoguchi
