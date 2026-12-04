# 播放历史

需要读取用户最近播放记录时，使用 `apiCall.play_record`。最低版本 **17.9.5**（iOS / Android）。

Native 会补齐公共参数和登录态。H5 不传 `psp_uid`。首页调用传 `{}`。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 调用方式

```javascript
iqiyi.nativeCallback('apiCall', 'play_record', {}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log(data.data.records)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| bodyStr | 否 | 可选扩展字段。值必须是 JSON 字符串，放入 HTTP body，不参与 qd_sf 签名。 |

## 成功回调

后端响应整体放在第一个参数。示例：

```javascript
{
  "code": 0,
  "data": {
    "records": [
      {
        "album_name": "灵魂摆渡·蝴蝶梦",
        "episode_info": "无",
        "category": "电影",
        "watch_progress": "100%",
        "last_watch_time": "2026/8/31 11:21",
        "album_h5_url": "https://m.iqiyi.com/v_xxx.html"
      }
    ]
  }
}
```

未登录或上游失败时，后端可能 fail-open 返回空列表 `{"code":0,"data":{"records":[]}}`，仍放在第一个参数。空列表是可处理的成功结果。

只有 Bridge、网络或请求组装失败才进入第二个 `error` 参数。

## 约束

1. 首页传 `{}`，不要传 `psp_uid`
2. 使用 `bodyStr` 时必须是 JSON 字符串，不要传对象
3. 第一个参数里的 `code: 0` 且 `records` 为空，按无记录处理，不要再当成 `error`
4. 只读取手册给出的记录字段：`album_name`、`episode_info`、`category`、`watch_progress`、`last_watch_time`、`album_h5_url`
