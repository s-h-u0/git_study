# シングルフォワード電源の電流経路と波形

[動画（26秒）](./COSEL_forward.mp4) ・ [回路図ガイド](./Forward_Guide.pdf) ・ [フライバック版](../flyback/)

白い縦線の時刻に合わせて、上の回路の電流経路が切り替わります。動く点は電流の向きを示します。速度は電流値に比例しません。

| 再生位置 | 回路の動き |
|---|---|
| 0〜6秒 | 交流入力、全波整流、PFC・平滑後の電圧 |
| 6〜10秒 | Q1 が ON。D1 を介して負荷に給電し、L1 の電流が増加 |
| 10〜14秒 | Q1 が OFF。D2 で還流しながら、Nd と D3 でトランスの磁束をリセット |
| 14〜16秒 | リセットが完了。L1 の電流は引き続き D2 を通る |
| 16〜26秒 | 同じ周期を点 A と L1 の電圧に注目して再生 |

[コーセル LFA100F](https://www.cosel.co.jp/tool/tag/pdf/SFJ_LFA.pdf#page=13) の方式と周波数を参考に、[TI SLVAFW4 図1](https://www.ti.com/lit/ab/slvafw4/slvafw4.pdf) をモデル化。前段の参考図は [TI TIDA-00701 図面1](https://www.ti.com/lit/df/tidrh06/tidrh06.pdf) です。各図の部品番号は独立しています。

実測値や実機の内部定数は使っていません。理想連続電流モード、360 V、Np:Ns:Nd = 6:1:6、140 kHz、デューティ比40%、100 µH、3 A を仮定。出力リップルと寄生素子の影響を省略しています。

## 動画の再生成

Ubuntuでの例。実行ディレクトリの同名ファイルを上書きします。

```sh
sudo apt install python3-pil fonts-noto-cjk ffmpeg
python3 forward.py --preview
python3 forward.py
```

他のOSでは日本語フォントのパスを変更し、libx264対応のFFmpegを用意してください。
