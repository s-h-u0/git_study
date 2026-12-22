# フライバック電源の波形

[動画を開く（26秒）](./COSEL_flyback.mp4)

最初の6秒で交流入力、全波整流、PFC・平滑後の電圧を比較します。その後は白い縦線に沿って、回路の動作と6つの波形を同時に追えます。

- 6〜10秒　MOSFETがONになり、一次電流が増加。出力コンデンサが負荷に給電します。
- 10〜16秒　MOSFETがOFFになり、巻線電圧が反転。二次電流が負荷電流を上回る間、コンデンサが充電されます。
- 16〜26秒　同じ動作をもう一度再生します。

[コーセル PLAシリーズの資料](https://www.cosel.co.jp/tool/tag/pdf/SFJ_PLA.pdf#page=16)にあるPLA100Fの回路方式を参考にした理想モデルです。実機の測定値ではありません。直流360 V、巻数比10対1、100 kHz、デューティ比40%、連続電流モードを仮定しています。

## 再生成

Ubuntuでの実行例です。動画はカレントディレクトリの同名ファイルに上書きされます。

```sh
sudo apt install python3-pil fonts-noto-cjk ffmpeg
python3 flyback.py --preview
python3 flyback.py
```

他の環境では日本語フォントのパスを変更し、libx264対応のFFmpegを用意してください。
