---
name: interactive-app-guide
description: >-
  爱奇艺轻互动应用开发指南：在 App WebView / 沙箱内接入 H5 与 JSBridge，并打包成可上传的 zip。
  新建或改写轻互动页、打包上传，或接入页面分享、奖励广告、本地存储、地理位置、陀螺仪、相册选图与保存图片、保存视频到相册、摄像头或麦克风权限、用户头像昵称、用户收藏/赞过/关注/注册时间/弹幕评论/追剧/预约、播放历史、排行榜、设备震动、设置屏幕方向或敏感词检测时使用。
metadata:
  version: "1.2.0"
---

# 轻互动应用开发指南

**轻互动应用是一种运行在爱奇艺 App 内的 H5 互动页**：你写标准网页，开发完成后打包成 `.zip` 上传至爱奇艺号后台。它本质就是 Web，HTML/CSS/JS 经验直接适用——只是跑在受控容器里。需要端内能力时，先引入 `iqiyi.js`，再按下表对应文档接入 JSBridge。

目标产物：符合包体结构要求的 **`.zip` 静态包**，在 App WebView 内可联调。

页面需先引入爱奇艺 JSSDK，再通过 `iqiyi.nativeCallback` 调用：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

权限类能力（地理位置、相册、摄像头、麦克风、用户资料）按需申请。用户拒绝或取消时，应用仍应可运行，不要把权限当启动前提。

## 何时使用

- 从零新建轻互动页并打包
- 将已有 H5 改写为轻互动应用规范并打包
- 需要页面分享、奖励广告、本地存储、地理位置、陀螺仪、相册选图与保存图片、保存视频到相册、摄像头或麦克风权限、用户头像昵称、用户收藏 / 赞过 / 关注 / 注册时间 / 弹幕评论 / 追剧 / 预约、播放历史、排行榜、设备震动、设置屏幕方向或敏感词检测
- 开发完成后打包上传至爱奇艺号后台

## 互动应用包结构

开发完成后，将构建产物按本章要求打包并上传至爱奇艺号后台。上传器会检查包体结构、入口文件、文件类型、资源路径和受限代码；客户端真机验证用于确认 WebView 与 JSBridge 行为。

最小目录示意（以下结构仅用于说明；入口文件名和目录限制以正式规范为准）：

```text
interactive-app.zip
├── index.html
├── css/
│   └── app.css
├── js/
│   └── app.js
└── assets/
    └── cover.png
```

## 工作流程

每一步**动手前必须先读对应 reference 并严格遵守其全部约束**，不要凭记忆产出：

1. **编写页面** — 以 `index.html` 为入口，按上方包结构组织资源
2. **端内能力（按需）** — 需要 JSBridge 时，先引入 `iqiyi.js`，再读下方 Reference 表对应文档并严格接入。参数、回调与约束一律以对应 reference 为准
3. **打包上传** — 打成 `.zip` 后上传至爱奇艺号后台，再在真机验证

## Reference

| 文档 | 何时读 |
| --- | --- |
| [share.md](references/share.md) | 接入分享时 |
| [ad.md](references/ad.md) | 接入奖励广告时 |
| [storage.md](references/storage.md) | 接入本地存储 / 持久化读写时 |
| [location.md](references/location.md) | 读取地理位置时 |
| [gyroscope.md](references/gyroscope.md) | 接入陀螺仪时 |
| [media.md](references/media.md) | 读取相册或保存图片到相册时 |
| [video.md](references/video.md) | 保存视频到系统相册时 |
| [camera.md](references/camera.md) | 申请摄像头权限时 |
| [microphone.md](references/microphone.md) | 申请麦克风权限时 |
| [user.md](references/user.md) | 读取用户头像昵称时 |
| [user-info.md](references/user-info.md) | 读取用户收藏、赞过、关注、注册时间、弹幕评论、追剧或预约时 |
| [play-record.md](references/play-record.md) | 读取播放历史时 |
| [rank.md](references/rank.md) | 读取或上报排行榜时 |
| [vibrate.md](references/vibrate.md) | 触发设备震动时 |
| [screen.md](references/screen.md) | 需要固定横/竖屏或恢复跟随系统时 |
| [sensitive-word.md](references/sensitive-word.md) | 提交用户输入前做敏感词检测时 |
