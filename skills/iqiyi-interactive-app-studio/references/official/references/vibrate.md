# 设备震动

需要一次触感反馈时，使用 `Device.vibrate`。最低版本 **17.10.0**（iOS / Android）。

这是一次性接口。成功用第一个参数，失败用第二个参数。本文不定义成功结果字段，也不定义专用错误码。不要依赖未约定的字段做业务判断。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 调用方式

```javascript
iqiyi.nativeCallback('Device', 'vibrate', {
  type: 'success'
}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log(data)
})
```

`module` 为 `Device`，`method` 为 `vibrate`，大小写敏感。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| type | 是 | 反馈类型，使用下表中的小写字符串。 |

| type | 含义 |
| --- | --- |
| selection | 选择或切换反馈 |
| light | 轻碰撞反馈 |
| medium | 中等碰撞反馈 |
| heavy | 重碰撞反馈 |
| success | 成功反馈 |
| warning | 警告反馈 |
| error | 失败反馈 |

## 约束

1. `type` 必须是上表中的小写字符串
2. 同一次调用只回调一次
3. 成功时不要读取未约定的字段
