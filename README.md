# 天使降临 · Do Not Be Afraid

One feather eclipses a cathedral. One eye follows a flock of pigeons. Then it looks at you.

**28 s · 9∶16 · 24 fps · 4K · Stereo · No dialogue**

[4K 正片](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/angel-28s-4k.mp4) · [1080p 正片](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/angel-28s-1080p.mp4) · [10 秒短版](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/angel-10s-1080p.mp4) · [全部制作资源 / Release](https://github.com/ToTopAI/totop-angel-descent/releases/tag/v1.0.0)

![分镜与成片对照，上一排为分镜，下一排为成片](stills/storyboard-vs-film.jpg)

从广场仰望哥特教堂。一根羽毛遮住塔尖，巨眼越过鸽群，望向镜头。第 23.75 秒，画面从地面切换到河谷上空，六翼在城市上方展开。

## 制作档案

| 路径 | 内容 |
| --- | --- |
| [剧本初稿](preproduction/04_天使降临/剧本_v01.md) · [定剪时码](render/docs/制作说明.md) | 初稿为 24 秒，成片为 28 秒，另有独立混音的 10 秒短版 |
| [概念设计](preproduction/概念图_01) · [分镜](preproduction/04_天使降临) · [美术原图](originals) | 包含初版、第四幕三种尺度、C 版修订稿、城市全景及对应提示词 |
| [渲染工程说明](render/README.md) · [Python](render/src) · [GLSL](render/shaders) | 两组摄影机、程序化云层、羽毛、角膜、鸽群、城市与音频制作 |
| [声音与素材来源](render/docs/声音与素材.md) · [剪辑计划](render/editorial-plan.json) | 录音来源、合成配乐、分轨与合成顺序 |
| [无字封面](stills) · [审片记录](render/docs/审片记录.md) | 4K 剧照、分镜对照、时间线和声音数据 |
| [制作过程](development) · [校验清单](SHA256SUMS.txt) | 初剪画面对照、早期渲染器和下载文件的校验值 |

## 使用工程

完整工程和视频在 [Releases](https://github.com/ToTopAI/totop-angel-descent/releases/tag/v1.0.0)。Git 仓库可直接浏览制作代码、美术和文档。要重新渲染，请下载完整工程包，里面已放好几何数据、深度图、参考素材、混音和七条分轨。

| 文件 | 用途 |
| --- | --- |
| [angel-render-project.zip](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/angel-render-project.zip) | 可独立解压的完整渲染工程，安装依赖后按包内 README 操作 |
| [angel-layout.blend](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/angel-layout.blend) | Blender 5.2 三维预演，已打包纹理和声音，回到第 1 帧开始播放 |
| [negative_2160.mp4](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/negative_2160.mp4) | 2160 × 3840、10 位 4∶4∶4 无声画面母版。放到解压工程的 renders 目录可直接重新混音、编码 |
| [angel-review.zip](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/angel-review.zip) | 帧序列抽查、镜头对照、编码设置及声音校验记录 |
| [angel-development.zip](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/angel-development.zip) | 早期有声初剪、第一版混音和分轨、预演中间数据与制作辅助脚本 |
| [SHA256SUMS.txt](https://github.com/ToTopAI/totop-angel-descent/releases/download/v1.0.0/SHA256SUMS.txt) | 发布附件的 SHA-256 |

正片由本地 ModernGL 和 GLSL 逐帧渲染。Blender 文件用于调机位和预演。教堂正面与部分翼面使用分镜纹理和起伏网格，大幅绕拍需要补模。美术阶段使用 ImageGen，视频制作没有调用视频生成模型。

## English

The [release](https://github.com/ToTopAI/totop-angel-descent/releases/tag/v1.0.0) includes the film, social cut, a packed Blender layout, a 10-bit silent picture master, production files and review material. Download **angel-render-project.zip** to re-render with the geometry, textures, audio stems and Python/GLSL sources in place. The Blender file is an editable previs. The final frames came from the OpenGL renderer. The relief meshes are designed for the two camera setups. See the [source notes](render/docs/声音与素材.md) for third-party recordings and depth data.
