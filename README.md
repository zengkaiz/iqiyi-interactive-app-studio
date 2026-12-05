# 爱奇艺互动小应用制作工程

在 Codex 里输入一个想法，可以用这里的技能制作爱奇艺 H5 互动小应用。技能会按玩法生成整套界面美术，把背景、道具、主题图标等接入页面，再按手机尺寸检查裁切和文字可读性。制作时需要可用的图像生成工具。完成后交付接入激励复活的源码、应用 ZIP、同风格封面和可复制到爱奇艺号的发布资料。

```text
用 $iqiyi-interactive-app-studio 做一个“听雨辨节奏”的竖屏互动小应用。
听完一段雨声后点出节拍，连续答对三段过关。准备好发布材料。
```

[技能入口](skills/iqiyi-interactive-app-studio/SKILL.md) · [发布表单规则](skills/iqiyi-interactive-app-studio/references/publishing.md) · [复活机制](skills/iqiyi-interactive-app-studio/references/revive.md)

## 在另一台电脑安装

克隆本仓库。在仓库根目录执行以下命令，把制作技能加入 Codex 的个人技能目录。保留此工作副本，后续更新仓库即可同步技能。

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
ln -s "$PWD/skills/iqiyi-interactive-app-studio" "${CODEX_HOME:-$HOME/.codex}/skills/iqiyi-interactive-app-studio"
```

新作品默认放在 `apps/<作品短名>/` 下，每个作品独立保存源码和发布材料。已有工程可沿用原目录。技能附带官方模板、端内接口参考、复活模块与发布打包脚本。打包需要 Python 3.9 或以上和 Pillow 10 或以上。维护者可以在仓库根目录运行 `node --test tests/revive.test.mjs` 和 `python3 -m unittest discover -s tests` 检查这两个工具。

[爱奇艺发布页](https://creator.iqiyi.com/interactive-app/catalog/create) · [开发者手册](https://pages.iqiyi.com/up/interactive-app.html)
