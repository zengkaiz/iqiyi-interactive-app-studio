# 排行榜

需要读取排行榜或上报分数时，使用 `apiCall.rank` 和 `apiCall.rank.report`。最低版本 **17.9.5**（iOS / Android）。

`game_id` 由 Native 从当前小应用上下文补齐，不要求 H5 传入。

业务错误（未登录、验签失败等）仍放在第一个参数；只有网络或 Bridge 失败才使用第二个 `error`。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 读取榜单

```javascript
iqiyi.nativeCallback('apiCall', 'rank', {
  score_line: 'level',
  rank_dimension: 'total',
  order: 'desc',
  top_n: 10
}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log(data.data.list, data.data.self)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| score_line | 是 | 玩法线短名。 |
| rank_dimension | 是 | 查询的单个榜单维度，例如 `total`。 |
| order | 是 | 排序方向，`asc` 或 `desc`。 |
| top_n | 否 | 默认 10，上限 10。 |

成功响应示例：

```javascript
{
  "code": 0,
  "data": {
    "list": [
      {
        "uid": 1001,
        "score": 990,
        "rank": 1,
        "nickname": "昵称",
        "avatar": "https://example.com/avatar.png",
        "gender": ""
      }
    ],
    "self": null
  }
}
```

空榜是正常成功结果。

## 写入榜单

上报成功不返回整榜。需要展示榜单时再调用 `apiCall.rank`。

```javascript
iqiyi.nativeCallback('apiCall', 'rank.report', {
  score_line: 'level',
  score: 900,
  dims: '[{"d":"total","order":"desc"}]'
}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log(data.data)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| score_line | 是 | 玩法线短名。 |
| score | 是 | 本局分数，后端按整数处理。 |
| dims | 是 | JSON 数组字符串，例如 `[{"d":"total","order":"desc"}]`。 |

成功响应示例：

```javascript
{
  "code": 0,
  "data": {
    "score_line": "level",
    "order": "desc",
    "write_score": 900,
    "new_record": false,
    "set_dims": ["city:beijing"],
    "best": {
      "score": 900,
      "order": "desc",
      "dims": ["total", "city:beijing"]
    }
  }
}
```

## 约束

1. 不要传 `game_id`
2. `dims` 必须是 JSON 数组字符串，不要传数组对象
3. `top_n` 不要超过 10
4. 上报成功后不要把返回体当成榜单列表；读榜单独调用 `apiCall.rank`
5. 第一个参数里的业务失败不要误判成网络错误；只有第二个参数 `error` 才是网络或 Bridge 失败
