# 用户信息

需要读取当前登录用户的收藏、赞过、关注、弹幕评论、追剧、预约，或首次注册时间时，使用对应的 `apiCall.*`。最低版本 **17.10.0**（iOS / Android）。

列表类接口最多返回 50 条。未登录、登录态无效或上游失败时，第一个参数仍可能是 `code` 为 `0` 的空结果，不要当成 Bridge 失败。只有 Bridge、网络或请求组装失败才使用第二个 `error`。

多个接口返回的 `jump_url` 当前是空字符串，不要当作可跳转地址。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 调用方式

`module` 固定为 `apiCall`，`params` 固定传 `{}`。

```javascript
iqiyi.nativeCallback('apiCall', 'collect_list', {}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log(data.data.items)
})
```

其余接口把 `method` 换成下表中的名称。除 `register_time` 读 `data.data.iqiyi_register_time` 外，都读 `data.data.items`。

| 能力 | method |
| --- | --- |
| 用户收藏列表 | `collect_list` |
| 用户赞过列表 | `like_list` |
| 用户首次注册时间 | `register_time` |
| 用户关注列表 | `follow_list` |
| 用户弹幕和评论 | `comment_bullet_list` |
| 用户追剧列表 | `chase_list` |
| 用户预约列表 | `subscribe_list` |

## 用户收藏列表

`apiCall.collect_list`。成功时读取 `data.data.items`。

| 字段 | 说明 |
| --- | --- |
| title | 专辑或视频标题。 |
| category | 频道文案，例如电视剧。 |
| collect_date | 收藏日期，格式 YYYY-MM-DD。 |
| jump_url | 当前为空字符串。 |

## 用户赞过列表

`apiCall.like_list`。成功时读取 `data.data.items`。

| 字段 | 说明 |
| --- | --- |
| title | 标题。 |
| publisher | 当前为空字符串。 |
| like_time | 点赞时间，格式 yyyy-MM-dd HH:mm。 |
| jump_url | 当前为空字符串。 |

## 用户首次注册时间

`apiCall.register_time`。成功时读取 `data.data.iqiyi_register_time`。无数据时该字段为空字符串，`code` 仍可能为 `0`。

```javascript
{
  "code": 0,
  "data": {
    "iqiyi_register_time": "2019-06-01"
  }
}
```

## 用户关注列表

`apiCall.follow_list`。成功时读取 `data.data.items`。

| 字段 | 说明 |
| --- | --- |
| uid | 被关注用户 uid。 |
| nickname | 昵称，查不到时为空字符串。 |
| entity_type | 实体类型。 |
| entity_type_name | `1` 为个人，`4` 为爱奇艺号，其他为空字符串。 |
| bi_followed | 是否互相关注。 |
| follow_time | 关注时间，格式 yyyy-MM-dd HH:mm。 |
| auth_mark | 爱奇艺号认证标记，查不到时为 `-1`。 |
| auth_mark_name | `3` 为黄 V，`4` 为绿 V，其他为「无」。 |

## 用户弹幕和评论

`apiCall.comment_bullet_list`。弹幕和评论按发布时间合并后最多返回 50 条。成功时读取 `data.data.items`。

| 字段 | 说明 |
| --- | --- |
| content | 弹幕或评论正文。 |
| type | `弹幕` 或 `评论`。 |
| likes | 点赞数。 |
| publish_time | 发布时间，格式 yyyy-MM-dd HH:mm。 |
| video_title | 关联视频标题，查不到时为空字符串。 |
| jump_url | 当前为空字符串。 |

## 用户追剧列表

`apiCall.chase_list`。成功时读取 `data.data.items`。

| 字段 | 说明 |
| --- | --- |
| title | 标题。 |
| category | 频道文案。 |
| follow_status | `已追完` 或 `在追`。 |
| duration | 观看时长文案，例如 `30分钟`、`1.5小时`。没有时为空字符串。 |
| score | 用户评分。没有时为空字符串。 |
| jump_url | 当前为空字符串。 |

## 用户预约列表

`apiCall.subscribe_list`。成功时读取 `data.data.items`。

| 字段 | 说明 |
| --- | --- |
| title | 标题。 |
| category | 频道文案。 |
| online_status | `已上线` 或 `未上线`。 |
| release_date | 已上线时为 YYYY-MM-DD，未上线时为 `无`。 |
| qipuId | 内容 ID。 |
| sourceQipuId | 来源内容 ID。 |
| jump_url | 当前为空字符串。 |

## 约束

1. 调用传 `{}`，不要传 `psp_uid`、`psp_cki` 或其他公共参数
2. 第一个参数里 `code` 为 `0` 的空结果按无数据处理，不要当成 Bridge 失败
3. `jump_url` 当前为空字符串，不要当作可跳转地址
4. 只读取各接口列出的字段
