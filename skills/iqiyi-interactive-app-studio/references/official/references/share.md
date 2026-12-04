# 分享

基线13.5.5及以上版本的WebView由 `SharePlugin` Plugin提供以下API。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用分享 API。

# share 调用分享

调用方式:

```javascript
iqiyi.nativeCallback("Share", "share", {}, function callback(data, error) {
  console.log(data);
});
```

正常返回(data):

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| type | string | 分享类型,自定义入口为 custom |
| position | number | 自定义入口点击的位置，从0开始 |

异常返回(error): 分享取消或者分享失败

```javascript
// onShare及share公共参数定义
/*
title       分享标题
desc        分享描述
imgUrl      分享图标链接(当shareType 为3时该参数为需要分享的图片链接)
link        分享页面链（如果 shareType=5，该链接也需要填写，作为不支持小程序的H5替代方案）
mp_imageUrl 当类型为小程序时，分享的图片链接（shareType=5时必须）
mp_path     当类型为小程序时, 分享的小程序路径（shareType=5时必须。如果设置了该参数，shareType则为5，不可改变）
shareType   （ios 12.8.0起支持）用于标识分享的类型，默认为0
            0：表示分享的类型为视频
            1：分享的类型为webpage
            2：分享的类型为文本
            3：分享的类型为图片 (iOS 也适用)
            4：分享的类型为动图gif
            5：分享的类型为小程序（非必须）
shareArray  分享平台，仅在页面调用分享时有效。取值是个数组，选择要分享的平台，如果只有一个，则直接拉起分享，不展示底部选择浮层。平台标识符如下表。
customShareArray 自定义分享入口，取值是个数组；给name值和icon，icon通过base64传递，如：[{"name":"123","icon":"123"}]
dialogTitle 分享选择浮层的标题
gifUrl 分享时添加fiUrl字段，用于分享动图
bizStatistics  安卓端类型为Object，ios端类型为string或者object； 统计参数，支持传mcnt
isLocalImg     安卓端参数；仅iqiyi.share支持
imgBase64Str   安卓端仅iqiyi.share支持
showWbDesc     安卓端参数
hideWeiboTitle 安卓端参数
username    当类型为小程序时, 小程序名称（ios端支持）
isPrintScreen 分享图是否使用截屏（传"1"代表使用截屏，ios端支持）
shareFrom   分享来源类型（ios端支持）
hideToast   是否不显示分享toast提示（传"1"代表不显示, ios端支持）
channelArray 自定义分享平台，取值是个数组，与shareArray字段作用类似，建议使用shareArray（ios端支持）
*/
```

shareArray参数可取值：

| 标识 | 平台 | 版本限制 |
| --- | --- | --- |
| wechat | 微信好友 |  |
| wechatpyq | 微信朋友圈 |  |
| xlwb | 微博 |  |
| zfb | 支付宝 | IOS不支持 |
| qq | QQ |  |
| qqsp | QQ空间 |  |
| line | Line |  |
| fb | Facebook |  |
| link | 链接 |  |
| shortcut | 桌面快捷方式 |  |

customShareArray参数可取值：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| icon | base64 | base64格式自定义icon |
| iconUrl | string | 自定义icon url(ios支持) |
| name | string | 自定义icon名称 |
| position | number | 自定义入口在分享面板显示位置(ios支持) |
