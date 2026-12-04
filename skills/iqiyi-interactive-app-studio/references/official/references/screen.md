# 设置屏幕方向

需要把当前页面固定为竖屏、横屏，或改回跟随系统方向时，使用 `Device.setScreenOrientation`。最低版本 **17.11.0**（iOS / Android）。

这是一次性回调，也是非核心的本地能力。成功看第一个参数，失败看第二个参数。某些端或版本没有该接口时，不要强制校验调用结果，保持当前方向继续运行。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 调用方式

```javascript
iqiyi.nativeCallback('Device', 'setScreenOrientation', {
  orientation: 'landscape'
}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log(data.orientation)
})
```

`module` 为 `Device`，`method` 为 `setScreenOrientation`，大小写敏感。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| orientation | 是 | `portrait` 固定竖屏；`landscape` 固定横屏；`auto` 跟随系统方向。只接受这些小写字符串。 |

## 成功结果

成功时读取 `data.orientation`，只有 `portrait` 或 `landscape`。请求 `auto` 时也不返回 `auto`。

```javascript
{
  orientation: 'landscape'
}
```

## 约束

1. `orientation` 必须是 `portrait`、`landscape` 或 `auto`
2. 同一次调用只回调一次
3. 调用失败、没有回调或接口不存在时，不要中断页面，也不要反复重试
