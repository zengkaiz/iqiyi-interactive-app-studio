# 敏感词检测

提交用户输入前，需要检测文本是否包含敏感词时，使用 `apiCall.sensitive_word.check`。最低版本 **17.9.5**（iOS / Android）。

业务错误（未登录、参数错误、检测不可用）仍在第一个参数。只有 Bridge 或网络失败才使用第二个 `error`。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 调用方式

```javascript
iqiyi.nativeCallback('apiCall', 'sensitive_word.check', {
  content: '用户输入的待检测文本'
}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  if (data.code !== 0 || !data.data.passed) {
    console.warn(data.msg, data.data && data.data.hitting)
    return
  }
  console.log('passed')
})
```

`module` 为 `apiCall`，`method` 为 `sensitive_word.check`，大小写敏感。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| content | 是 | 待检测文本。trim 后长度 1～500。 |
| task_id | 否 | 字符串。不传时由服务端生成，并在成功结果里回显。 |

## 成功结果

允许继续发布的条件是 `data.code === 0` 且 `data.data.passed === true`。未通过时 `data.data.hitting` 是命中列表，元素包含 `level`、`key_word`、`original_word`、`type`、`count`。`level == 1` 表示不可发布。

```javascript
{
  code: 0,
  data: {
    passed: true,
    max_level: 0,
    hitting: [],
    task_id: '4570_123456_1730000000000'
  }
}
```

`code` 不是 `0` 时读取 `data.msg`，例如未登录、参数错误、检测服务暂不可用。这些仍在第一个参数，不要当成 `error`。

## 约束

1. 只传 `content`，需要时再加 `task_id`
2. `passed` 不是 `true` 时不要继续提交或发布
3. 业务错误看第一个参数的 `code` / `msg`，不要当成第二个 `error`
