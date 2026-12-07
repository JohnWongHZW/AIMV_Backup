# AIMV_Backup

使用不同 AI 模型纯代码程序化制作的歌曲 MV 备份仓库，打开对应文件夹即可查阅完整渲染源码、分镜设计与构建思路。

> **命名规则**：文件夹按 `歌曲名_AI模型` 命名（前半部分为曲目名称，后半部分为参与创作/编写代码的 AI 模型）。

---

## 收录作品一览

| 目录 | 曲目 / 出处 | AI 模型 | 视觉风格与技术栈 | 详情文档 |
| :--- | :--- | :---: | :--- | :---: |
| [`Ex_Nihilo_Gemini`](./Ex_Nihilo_Gemini) | **《无中生有 Ex Nihilo》**<br>HOYO-MiX / 當山みれい（《崩坏：星穹铁道》） | **Gemini** | 数码像素风 · 13 幕分镜<br>Python + Numba 像素着色器 + Bayer 4×4 抖动 + 点阵双语卡拉 OK | [查看文档](./Ex_Nihilo_Gemini/README.md) |
| [`Flares_Gemini`](./Flares_Gemini) | **《耀斑 (Flares of the Blazing Sun)》**<br>HOYO-MiX / YMIR（《崩坏：星穹铁道》） | **Gemini** | 高清像素数码风 · 34 组叙事镜头<br>Python 像素精灵 + ModernGL 4 通道 GPU 着色器 + 荧光辉光 | [查看文档](./Flares_Gemini/README.md) |
| [`Remember_Claude`](./Remember_Claude) | **《Remember》**<br>yuigot / 月見ヤチヨ (cv. 早見沙織)（『超かぐや姫！』） | **Claude** | 水彩金墨绘本风 · 11 套独立 `.glsl` 着色器<br>Python + 纯 GLSL 片元着色器实时生成 + 节拍/鼓点同步 | [查看文档](./Remember_Claude/README.md) |
| [`Remember_Gemini`](./Remember_Gemini) | **《Remember》**<br>yuigot / 月見ヤチヨ (cv. 早見沙織)（『超かぐや姫！』） | **Gemini** | 光绘星月绘本 × 大气电影感 · 11 幕分镜<br>程序化矢量超采样图层 + GLSL 330 HDR 管线 + GPU 3D 粒子 | [查看文档](./Remember_Gemini/README.md) |

> **同曲对比**：《Remember》同时收录了 [`Remember_Claude`](./Remember_Claude) 与 [`Remember_Gemini`](./Remember_Gemini) 两个版本，可直观对比不同 AI 模型在同一首曲目下的镜头叙事、美学取向与渲染架构差异。

---

## 仓库说明

- **100% 程序化渲染代码**：所有项目均由代码与着色器逐帧生成画面（零 AI 生图素材），经 FFmpeg 编码输出 `1920×1080 @ 24fps` 视频。
- **不含音频与成片**：出于版权与仓库体积考虑，本仓库仅备份源码、着色器、字体/分析数据及说明文档；如需本地复现渲染，请自行准备原曲音频（及对应 LRC 歌词），并参考各子目录下的 `README.md` 运行。
