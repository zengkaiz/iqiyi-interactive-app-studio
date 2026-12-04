# 激励广告

当轻互动应用希望接入激励广告，并在用户完成广告观看后解锁内容、解锁关卡或获得复活机会等场景时，使用此 JS Bridge。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

只接受主 Frame 且当前 URL 已通过沙箱 URL Policy 的调用。子 Frame、未授权页面不要调用。

## 调用方式

```javascript
iqiyi.nativeCallback('Ad', 'showRewardAdByH5Game', {}, function (data) {
  console.log('ad finished', data.code, data.message)
})
```

第二个参数固定传空对象 `{}`。同一次调用只会触发一次回调；已有未完成的奖励广告请求时不要再次调用。

## 回调结果

`Ad.showRewardAdByH5Game` 只使用第一个回调参数 `data`，不使用第二个 `error` 参数，也不返回 `error` 字段。无论激励成功、广告失败或其它异常，均通过 `callback(data)` 返回，并且同一次调用只回调一次。

`data` 始终包含 `code` 和 `message`：

| code | 含义 | message |
| --- | --- | --- |
| `1001` | 激励成功 | `激励成功` |
| `1002` | 拉起广告成功但激励失败 | `拉起广告成功但激励失败` |
| `1003` | 广告加载失败 | `广告加载失败` |

示例：

```javascript
iqiyi.nativeCallback('Ad', 'showRewardAdByH5Game', {}, function (data) {
  switch (data.code) {
    case 1001:
      // 激励成功，发放奖励
      break
    case 1002:
      // 拉起广告成功但激励失败
      break
    case 1003:
      // 广告加载失败
      break
    case 'exception':
      // 未分类异常
      console.error(data.message)
      break
  }
})
```

除以上三个业务结果码外，不再定义其它具体广告业务码。发生未分类异常时仍通过 `callback(data)` 返回：

```javascript
{
  "code": "exception",
  "message": "具体异常信息"
}
```

H5 不要读取第二个回调参数，也不要根据 Native 内部字段或未约定的事件字段进行业务分支。

## 联调检查

1. 在爱奇艺 App 轻互动应用沙箱内验证，浏览器直开或普通 WebView 无此能力
2. 使用精确名称 `Ad` / `showRewardAdByH5Game`（大小写敏感）
3. 每次调用只处理 `callback(data)`，通过 `data.code` 区分结果
4. 激励发放只认 `code=1001`；`1002` 和 `1003` 均不发放奖励
5. 不要并发请求；上一请求完成后再调
6. 第二个参数固定传空对象，不传业务参数
