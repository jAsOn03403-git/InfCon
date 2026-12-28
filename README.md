# InfCon　六键直滑音游手台

**v1.1 · 按键灯与独立 Esc · C 档**　｜　[整套下载](https://github.com/jAsOn03403-git/InfCon/releases/tag/v1.1)　·　[装配指南](Docs/Build.md)　·　[每台用料](BOM.csv)　·　[非商业许可](LICENSE.md)

![深蓝色圆角外壳、六颗透色键帽与紫色推子，设计渲染示意](Docs/InfCon.png)

用六颗机械轴打音符，用拇指左右推移 100 mm 直滑电位器。RP2040-Zero 通过一根 USB-C 数据线供电并同时报告键盘和鼠标。左手 S、D、F，右手 J、K、L。左上角有独立的 Esc。按住哪颗主键，哪颗就亮，松开即灭。推子停在原位，电脑收到的是相对 X 位移。游戏里可自行绑定按键并调整灵敏度。

## 选对版本

| 版本 | 电路板与固件 | 上盖和帽子 |
| --- | --- | --- |
| [v1.0 · 原版](https://github.com/jAsOn03403-git/InfCon/releases/tag/v1.0) | 原始打样的 R2.0 手焊板，六键无灯 | 六孔上盖、光面 C 档推子帽 |
| **v1.1 · 当前版** | 六颗独立白灯，新增 GP14 接 Esc，七键固件 | 七孔上盖、九道防滑槽 C 档推子帽 |

**已装 v1.0 的玩家可以直接[下载防滑推子帽](Mechanical/Print/02_Caps/Fader_9T_C.stl)**。两版通用底盘、MX 键帽和推子接口。要增加 Esc 和灯光，请换用本版 PCB、上盖和固件。两版都保留 **29 mm 键推距**，推子直焊在板上，帽子居中。

**采购前先看轴体。** 主键使用允许两根 LED 引脚贯穿的 MX 轴。只支持贴片灯的轴不能直接装本版直插灯。六颗灯分别由对应的轴触点接通，不占额外 GPIO。Esc 无灯。详见[灯脚与极性说明](Docs/Build.md#led)。

| 需要做什么 | 对应文件 |
| --- | --- |
| 看电路和改板 | [KiCad 9 工程](KiCad/InfCon.kicad_pro) · [原理图 PDF](Docs/Schematic.pdf) · [PCB 正面](Docs/Board.png) |
| 打样 | [嘉立创裸板 Gerber](JLC/InfCon-v1.1-Gerber.zip) · [1∶1 孔位与 JP1](Docs/Assembly-1to1.pdf) |
| 打印和改模 | [外壳](Mechanical/Print/04_Case) · [C 档键帽与推子帽](Mechanical/Print/02_Caps) · [STEP 装配模型](Mechanical/CAD/InfCon_assembly.step) · [参数源码](Mechanical/Source/design.py) |
| 刷入和调试 | [UF2](Firmware/InfCon-v1.1.uf2) · [固件源码](Firmware) · [离线测试页](Docs/Input-test.html) |
| 复核 | [电气与制板检查](Checks/Release.txt) · [全部检查记录](Checks) |

## 关于更名

本包使用 InfCon 名称。原始打样板的旧名称不影响使用。此次仅更新名称和相应的文件、丝印及 USB 标识，布线、钻孔、几何尺寸和按键映射不变。已有手台可继续使用旧固件。需要更新 USB 显示名称时，请刷入同版本的 InfCon 固件。

## 从图纸到手台

PCB 为 190 × 85 mm 双层板。外壳约 198 × 93 × 21.8 mm，不含键帽。主键组内间距 25 mm，F 和 J 相隔 50 mm。手大或习惯伸直拇指的玩家可能觉得 29 mm 偏近，建议先按实际尺寸试摆。C 档代表轴孔配合尺寸，不能保证适配所有品牌的轴和打印机。

### 当前验证范围

KiCad 9 的 ERC、DRC、未连接项及图板一致性检查均为零问题。固件已编译，主机测试覆盖七键的 128 种状态。打印件通过[几何检查](Checks/Mechanical.txt)和 [H2C 单色离线切片](Checks/Slicing.json)。**v1.1 还没有实际打板和完整游戏测试**。优先验证灯与轴的配合、3.3 V 下亮度、七键同时输入、快速连打时的推子稳定性。

![俯视布局](Docs/Layout.png)

## 制作分工与使用范围

jAsOn03403-git 提出需求、试手感、决定修改方向，负责实物焊接和组装。Codex 根据反馈完成电路、PCB 布局布线、外壳与帽子建模、固件和发布整理。项目为个人制作，与游戏官方及元件厂商无隶属关系。图片为设计示意，文件检查不能代替装机和游戏实测。

源文件可供非商业制作和修改。原创硬件、模型和文档采用 CC BY-NC 4.0，原创软件采用 PolyForm Noncommercial 1.0.0。第三方许可单独保留。详见[许可范围](LICENSE.md)。
