# 摄像头权限

需要使用摄像头画面时，先调用 `Camera.requestAccess` 校验轻应用与系统摄像头权限。最低版本 **17.9.5**（iOS / Android）。

该 JS 只返回权限校验结果，不返回视频帧或 `MediaStream`。权限通过后，自行调用 `navigator.mediaDevices.getUserMedia({ video: true })`。

按需申请。用户拒绝或取消时应用仍应可运行。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 调用方式

`params` 固定传空对象 `{}`。

```javascript
iqiyi.nativeCallback('Camera', 'requestAccess', {}, function (data, error) {
  if (error) {
    console.warn(error.errorCode, error.message)
    return
  }
  if (data.data.granted) {
    navigator.mediaDevices.getUserMedia({ video: true, audio: false })
  }
})
```

## 成功回调

```javascript
{
  "code": 0,
  "data": {
    "granted": true
  }
}
```

## 失败回调

错误位于第二个参数 `error`：

| errorCode | 含义 | message 示例 |
| --- | --- | --- |
| `USER_CANCEL` | 取消轻应用授权弹窗 | 用户取消相机权限授权 |
| `PERMISSION_DENIED` | 拒绝轻应用或系统摄像头权限 | 用户拒绝相机权限 |
| `PERMISSION_ERROR` | 其他权限流程异常 | 相机权限校验失败 |

## 约束

1. 不要从该接口读取视频帧或 `MediaStream`
2. 仅在 `data.data.granted === true` 后调用 `getUserMedia`
3. 只按上表三个 `errorCode` 分支，不要自造其它权限码
4. 拒绝权限时给出说明并降级，不要因此无法进入应用
