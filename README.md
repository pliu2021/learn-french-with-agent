# learn-french-with-agent

## 我的法语练习

在 Codex 的 learn-french-with-agent 项目里说「今天有 20 分钟」就可以开始。也可以说「只有耳机，不方便说话」「继续上次」「今天练法国同事开会」「暂停，记一下」「看看最近进展」。时间是上限，随时可以结束。空闲日多练几轮，忙的时候直接跳过。

## 先试 6 次

目标是听完一段陌生的法国法语，能说清发生了什么、对方希望你做什么、有哪些条件。前两次分别用生活留言和工作沟通摸底。第 3 至 5 次针对反复漏听的地方换场景练习，例如从约时间切换到工期变动。第 6 次拿相近语速、时长和题型的新材料复测。按实际练习次数推进。

| 可用时间 | 本次怎么练 |
| --- | --- |
| 0 分钟 | 跳过，不补课 |
| 5 分钟 | 盲听 1 分钟，复述 1 分钟，回听和核对 2 分钟，用自己的话回应 1 分钟 |
| 15 分钟 | 旧句听辨 2 分钟，盲听与复述 4 分钟，精听和对照 6 分钟，口头回复 3 分钟 |
| 30 分钟 | 复习 3 分钟，盲听与追问 6 分钟，精听 10 分钟，角色扮演 8 分钟，回顾 3 分钟 |
| 60 分钟 | 上面 30 分钟，加休息 5 分钟、真实语料泛听 15 分钟、讨论和改述 10 分钟 |
| 90 分钟以上 | 再加一轮 30 分钟的不同场景练习。还有精力可继续泛听或自由对话，每轮结束都可以停 |

**先听后读。** 第一遍关掉字幕，用中文或法语概括，想不起来的地方留空。第二遍带着具体问题听，再写下卡住的几秒。看文字就懂的句子，标出没听出的音组，跟读后关掉文字再听常速。看了仍不懂的表达，放进新句子里练。最后用法语回应对方。

**用 GPT 练即兴反应。** 想开口时，把 Codex 给的场景和下面这段提示交给 GPT 语音。也可以留在 Codex 里用文字练。

> J’ai un niveau B2. Joue mon interlocuteur dans la situation indiquée. Parle en français de France, à débit naturel. Pose une seule question à la fois et attends ma réponse. Après trois échanges, donne-moi deux corrections utiles, puis fais-moi reformuler. Termine par un bref bilan à copier dans mon carnet, avec mes formulations et tes corrections.

把反馈贴回本项目，说「记录这次语音练习」。外部对话不会自动同步。本地文件保存学习记录，发给模型的内容会由相应服务处理。工作场景用虚构信息。

## 本地文件

- [进度](进度.md) 保存接续位置、实际表现和阶段回顾。
- [复习](复习.md) 保存需要换句再听的难点。
- [第一次练习](lessons/001/练习.md) 可以直接开始。先别打开同目录的 script.txt 和教师笔记。
- [Codex 教学约定](AGENTS.md) 供新会话接续使用。

## 语音生成

默认用本地 Phonon。运行 `bash synthesize.sh 001` 即可。每轮 15 个音色各一次，首课随机选 Noémie 或 Coralie，另一位在第 2 至 5 课随机出现。重听沿用本课音色。

### 可选微软语音

微软在线法国法语神经语音，客户端为第三方 edge-tts 7.4.2。已在 Intel Mac 上配置独立的 Python 3.11 环境 .online，依赖本机 ffmpeg、ffprobe。没有常驻服务。旧版音频仅留作对比。

- 在项目根目录运行 `bash synthesize.sh --edge 001` 只检查缓存，不联网。
- 新课准备好 lessons/002/script.txt 后，用 `bash synthesize.sh --edge 002 --online`。默认 Yvette 女声，男声加 `--voice Yves`。原文或音色变化会生成新目录。只发送虚构法语课文给微软，避免把私人材料写入课文。
- 常速和减速 18% 各合成一次，保留服务原始 MP3。生成目录含配套 SRT、逐句 WAV 和参数 info.json。字幕为服务提供的时间点，切句前后留约 90 毫秒，逐句边界可能有少量相邻语音。
- 网络或服务不可用时可继续使用本地缓存。不会换成系统语音。字幕文本校验不能替代人工试听。

## Voxtral 对比试听（可选，需 Mistral API 订阅权限）

在项目根目录运行 `.online/bin/python voxtral.py 001` 仅检查本地缓存。指定 `--online` 时，缓存未命中会向 Mistral 发送本课原文，可能计费。读取 MISTRAL_API_KEY 或终端隐藏输入，不将密钥保存到文件。遇到 HTTP 402 时先检查密钥所属工作区的 API 订阅，不自动重试。模型 voxtral-mini-tts-3-1，音色 voice_3137，表现力 4。仅生成常速 MP3，不能套用微软版的时间轴。

## 微软语音的 creative 预设

使用 `bash synthesize.sh --edge 001 --style creative` 读取缓存。首次生成时加 `--online`。常速 +6%，慢速 −13%，音高均 +5 Hz，音量不变。可在该课目录放置 creative.txt，用标点引导问句、转折和停顿，程序核对词序。没有该文件时沿用原文。creative 是本项目的预设名。默认 standard 保持不变，两版音频、字幕和切句各自独立。

## 本地 Phonon 法语语音

使用 [Gradium phonon-40m-fr](https://huggingface.co/gradium/phonon-40m-fr)，权重许可 CC BY-NC 4.0，供个人非商业练习。模型版本 dfb11c3a9bf695b4276d3fa6a79c99030e96813e。独立 Python 3.11 环境使用 ptts 0.10.0 和 numpy 2.4.6。

1. 个人账户在模型页接受条款，将 config.json、tokenizer.json、tokenizer.model、default-voice.safetensors、model.q8.gguf 下载到 Mac 下载文件夹。
2. 打开「安装法语语音.command」，校验文件并复制进 voices/phonon-40m-fr。保留 Downloads 中的原文件，无需令牌。
3. 后续在项目根目录执行 `.phonon/bin/python phonon_fr.py 001`，替换末尾课号即可。只加载本地 Q8 模型，4 线程，使用轮换音色。24 kHz WAV 保存在课程目录中，原文不变时复用缓存。与微软版时间轴独立。

[本地音色试听](samples/index.html) · [Gradium 官方音色库](https://huggingface.co/gradium/phonon-voices)

15 个法语音色已存放在 voices/fr，按试听编号或名字选择，例如 `.phonon/bin/python phonon_fr.py 001 --voice 10` 或 `.phonon/bin/python phonon_fr.py 001 --voice Augustin`。不指定时自动轮换，指定时不消耗轮次。使用 `.phonon/bin/python samples_fr.py` 可重新生成全部短样本。

## 公开同步与恢复

每次 Codex 课程结束或暂停保存时按 AGENTS.md 执行 `bash sync-course.sh`，提交学习日志、复习表、lessons 和音色轮换记录，推送后核对远端 main。离线时保留本地提交，联网后再次执行可补推。不在后台监控文件。

仓库含 [Gradium Phonon 法语模型](https://huggingface.co/gradium/phonon-40m-fr)、[Gradium 音色](https://huggingface.co/gradium/phonon-voices) 和 [Piper Siwis](https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium) 历史文件。详见 [第三方许可](THIRD_PARTY.md)。学习日志和课后同步的文件均公开可见，请勿写入私人信息。

在另一台已授权的电脑克隆后，运行 `uv venv --python 3.11 .phonon` 和 `uv pip install --python .phonon/bin/python ptts==0.10.0 numpy==2.4.6`，再运行 `bash synthesize.sh 001`。可选微软版需另建 .online 环境并安装 edge-tts==7.4.2 和 FFmpeg。
