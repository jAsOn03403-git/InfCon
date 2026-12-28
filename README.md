# Pulse06　六键直滑音游手台

**v1.0 · 直装原版 · C 档**　｜　[整套下载](https://github.com/jAsOn03403-git/Pulse06/releases/tag/v1.0)　·　[装配指南](Docs/Build.md)　·　[每台用料](BOM.csv)　·　[非商业许可](LICENSE.md)

![深蓝色圆角外壳、六颗透色键帽与紫色推子，设计渲染示意](Docs/Pulse06.png)

用六颗机械轴打音符，用拇指左右推移 100 mm 直滑电位器。RP2040-Zero 通过一根 USB-C 数据线供电并同时报告键盘和鼠标。左手 S、D、F，右手 J、K、L。推子停在原位，电脑收到的是相对 X 位移。游戏里可自行绑定按键并调整灵敏度。

## 先认版本

v1.0 对应实际打样的 **Pulse6-R2.0** 手焊板，原始 PCB 丝印和固件沿用 R2 命名。板上无按键灯和独立 Esc。使用模块自带的 USB-C，所有外接件均可直插手焊。只保留键排与推子中心相距 **29 mm** 的直装结构，帽子居中。

| 需要做什么 | 对应文件 |
| --- | --- |
| 看电路和改板 | [KiCad 9 工程](KiCad/Pulse6.kicad_pro) · [原理图 PDF](Docs/Schematic.pdf) · [PCB 正面](Docs/Board.png) |
| 打样 | [嘉立创裸板 Gerber](JLC/Pulse6-R2-Zero-Gerber.zip) · [1∶1 孔位与 JP1](Docs/Assembly-1to1.pdf) |
| 打印和改模 | [外壳](Mechanical/Print/04_Case) · [C 档键帽与推子帽](Mechanical/Print/02_Caps) · [STEP 装配模型](Mechanical/CAD/Pulse06_assembly.step) · [参数源码](Mechanical/Source/design.py) |
| 刷入和调试 | [UF2](Firmware/Pulse6-Zero-R2.uf2) · [固件源码](Firmware) · [离线测试页](Docs/Input-test.html) |
| 复核 | [电气与制板检查](Checks/Release.txt) · [全部检查记录](Checks) |

## 从图纸到手台

PCB 为 190 × 85 mm 双层板。外壳约 198 × 93 × 21.8 mm，不含键帽。主键组内间距 25 mm，F 和 J 相隔 50 mm。手大或习惯伸直拇指的玩家可能觉得 29 mm 偏近，建议先按实际尺寸试摆。C 档代表轴孔配合尺寸，不能保证适配所有品牌的轴和打印机。

![俯视布局](Docs/Layout.png)

## 制作分工与使用范围

jAsOn03403-git 提出需求、试手感、决定修改方向，负责实物焊接和组装。Codex 根据反馈完成电路、PCB 布局布线、外壳与帽子建模、固件和发布整理。项目为个人制作，与游戏官方及元件厂商无隶属关系。图片为设计示意，文件检查不能代替装机和游戏实测。

源文件可供非商业制作和修改。原创硬件、模型和文档采用 CC BY-NC 4.0，原创软件采用 PolyForm Noncommercial 1.0.0。第三方许可单独保留。详见[许可范围](LICENSE.md)。
