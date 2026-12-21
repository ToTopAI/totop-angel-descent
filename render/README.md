# 天使降临 · 渲染工程

[制作说明与分镜时码](docs/制作说明.md)　·　[声音和画面来源](docs/声音与素材.md)　·　[剪辑计划](editorial-plan.json)

工程是 24 fps 的两组镜头，编号从 0 起算。对应的 Blender 预演时间轴从第 1 帧开始。预演文件单独交付，不需要用 Blender 渲染正片。

## 环境

Windows 11，Python 3.12.10、支持 OpenGL 4.5 的显卡与 FFmpeg 9.1。随包提供 Python 依赖版本，软件、虚拟环境和模型权重没有放入压缩包。FFmpeg 需要包含 libx264、AAC 及 zscale。将 ffmpeg.exe 和 ffprobe.exe 放入 bin 或加入 PATH。

在新目录解压后，可用 PowerShell 配置以下环境。

```powershell
$env:PYTHONUTF8 = '1'
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 快速检查

在工程根目录运行。先渲染指定时刻的几帧，确认显卡和材质都能加载。

```powershell
.\.venv\Scripts\python.exe src/movie.py --width 432 -q 1 --times 1.8 7.1 12.9 15.125 18.8 20.2 22.9 26.6 --cols 4 --path work/check
```

完整的低分辨率有声检查版可用以下命令生成。

```powershell
.\.venv\Scripts\python.exe src/shoot.py -w 540 -q 1 -n 4 --crf 14 -o renders/check.mp4
.\bin\ffmpeg.exe -v error -y -i renders/check.mp4 -i mix/mix_v02.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -t 28 -movflags +faststart renders/check_sound.mp4
```

## 从源工程复现

已打包 28 秒和 10 秒的 24 位混音及 7 条 32 位浮点分轨。只改画面时可以跳过前两条声音命令。

```powershell
.\.venv\Scripts\python.exe src/track.py mix_v02 --stems
.\.venv\Scripts\python.exe src/teaser.py
.\.venv\Scripts\python.exe src/master.py --pace
.\.venv\Scripts\python.exe src/publish.py film master short
.\.venv\Scripts\python.exe src/audit.py film master short
```

- master.py 将 672 帧拆成 10 段渲染。分辨率为 2160 × 3840，各段每帧 12 至 32 次时空采样，快门覆盖 0.54 帧，10 位 4:4:4 中间文件写到 renders/negative_2160.mp4。按同一命令重启会核验已完成的分段。改变输入后请另设项目副本或新的 --name。--pace 只在两次 GPU 工作之间留出空隙。
- publish.py 输出到 deliver。使用 FFmpeg 逐帧取样，独立的短版声音与第 420–659 帧对应。finish_*.json 和 filtergraphs 下的文件记录了各版参数。
- 本地交付使用 video-editing 工作台进行候选文件校验后替换。原始编码参数、校验结果与最终哈希位于随附的审片包。在没有该工作台的电脑上，直接运行上面的 publish.py 和 audit.py 也会完成编码、解码、时序检查与校验值计算。
- 每个阶段均使用已有的输入。无需联网访问视频服务。不同显卡、驱动和编解码器版本可能造成逐像素及文件哈希差异。

## 重建 Blender 预演

```powershell
.\.venv\Scripts\python.exe src/layout_data.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup -t 5 --python-exit-code 1 --python src/layout_build.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup 'models/天使降临_三维预演.blend' -t 4 --python-exit-code 1 --python src/layout_check.py -- 52 153 311 452 498 546 571 638 672
```

layout_data.py 从原始顶点程序采样翼骨、羽毛、视线和机位，并为预演烘焙材质。layout_build.py 生成已打包的 .blend。layout_check.py 用 CPU 试渲指定帧，检查两套相机、可见性和资源打包情况。

## 可选的源数据重建

正常制作不需要此步骤。工程已包含已计算的深度图、视角配准数据、云场和三维网格。src/survey.py 只用于初次估计静态图像深度，需要按来源说明单独准备 work/depth.onnx。src/sound_sources.py 用于记录前期试听数据来源。需要重建这两项时再安装 docs/requirements_optional.txt。