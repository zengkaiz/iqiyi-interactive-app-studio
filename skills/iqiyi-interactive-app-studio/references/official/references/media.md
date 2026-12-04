# 相册

从相册选图，或把结果图写入系统相册时，使用 `Media.selectImage` 和 `Media.saveImageToGallery`。最低版本 **17.9.5**（iOS / Android）。

按需申请相册权限。用户拒绝时应用仍应可运行。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## Media.selectImage

用于从相册选择图片，或以静态相机图片选择器拍照选图。`mode=1` 是静态相机图片选择器，不是连续摄像头 `MediaStream`。

```javascript
iqiyi.nativeCallback('Media', 'selectImage', {
  mode: 0,
  forbidCrop: 1
}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  const imageBase64 = data.image
  console.log(imageBase64)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| mode | 否 | `0` 或缺省：相册；`1`：静态相机图片选择器。 |
| forbidCrop | 否 | 传 `1` 禁止裁剪；其他值或缺省允许编辑 / 裁剪。 |

成功时返回 JPEG 图片 Base64：

```javascript
{
  "image": "<JPEG Base64>"
}
```

图片超过约 500 KB 时会缩放到约 450 KB。H5 只读取 `image` 字段。

失败回调位于第二个参数 `error`，例如：

```javascript
{ "message": "返回异常" }
{ "message": "不支持的文件类型" }
{ "message": "未能获取到照片权限" }
```

用户取消图片选择器时，当前实现只关闭选择器，不调用该 JS 回调。

## Media.saveImageToGallery

用于将图片保存到系统相册，支持传入图片 URL 或 Base64。`url` 与 `base64` 至少传一个；同时存在时优先使用 `url`。URL 须满足当前沙箱 URL Policy。

传 URL：

```javascript
iqiyi.nativeCallback('Media', 'saveImageToGallery', {
  url: 'https://play.iqiyi.com/h_xxx/assets/result.jpg'
}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log('saved')
})
```

传 Base64：

```javascript
iqiyi.nativeCallback('Media', 'saveImageToGallery', {
  base64: '<Base64>'
}, callback)
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| url | 与 base64 至少传一个 | 图片 URL，走下载保存分支。 |
| base64 | 与 url 至少传一个 | 图片 Base64 数据；未传 url 时走解码保存分支。 |

保存成功时不返回业务数据。失败示例：

```javascript
{ "message": "参数有误" }
{ "message": "保存失败" }
```

## 约束

1. 需要连续摄像头画面时走 `Camera.requestAccess`，不要用 `selectImage` 的 `mode=1` 代替
2. 选图成功只读 `image`；用户取消时不要等待回调
3. 保存时不要同时依赖 `url` 和 `base64` 的合并结果；两者都传时以 `url` 为准
4. 包外图片 URL 必须满足沙箱 URL Policy
