# 用户头像昵称

需要展示当前登录用户的头像、昵称时，使用 `User.getProfile`。最低版本 **17.9.5**（iOS / Android）。

调用时会检查登录状态；未登录时按现有登录流程拉起登录。登录取消、登录失败或网络失败时，使用默认头像和昵称，不要因此无法进入页面。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 调用方式

`params` 固定传空对象 `{}`。

```javascript
iqiyi.nativeCallback('User', 'getProfile', {}, function (data, error) {
  if (error) {
    console.warn(error.errorCode, error.message)
    return
  }
  console.log(data.data.uid, data.data.avatar, data.data.nickname, data.data.gender)
})
```

## 成功回调

```javascript
{
  "code": 0,
  "data": {
    "uid": "123456789",
    "avatar": "https://example.com/avatar.png",
    "nickname": "小明",
    "gender": 1
  }
}
```

`data.data` 字段为 `uid`、`avatar`、`nickname`、`gender`。

## 失败回调

| errorCode | 含义 | message 示例 |
| --- | --- | --- |
| `LOGIN_CANCEL` | 用户取消登录 | 用户取消登录 |
| `LOGIN_FAILED` | 登录失败 | 登录失败 |
| `NETWORK_ERROR` | 网络请求失败 | 网络请求失败 |

## 约束

1. 只读取 `uid`、`avatar`、`nickname`、`gender`
2. 失败只按上表三个 `errorCode` 分支
3. `LOGIN_CANCEL`、`LOGIN_FAILED`、`NETWORK_ERROR` 时降级为默认头像和昵称，页面仍可使用
