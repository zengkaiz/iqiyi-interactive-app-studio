# 陀螺仪

需要根据手机倾斜控制画面时，使用 `Device.openGyroscope` 和 `Device.stopGyroscope`。最低版本 **17.9.5**（iOS / Android）。

`openGyroscope` 成功后，同一个回调会持续收到数据。不要把一次成功数据回调当作接口结束。离开页面时必须调用 `stopGyroscope`。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## 打开陀螺仪

```javascript
iqiyi.nativeCallback('Device', 'openGyroscope', {
  gyroUpdateInterval: 0.1,
  orientation: '1'
}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log(data.x, data.y, data.z, data.yaw, data.pitch, data.roll)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| gyroUpdateInterval | 是 | 回调间隔，单位为秒。小于等于 0 时按 0.01 处理。 |
| orientation | 是 | 传字符串 `"1"` 时额外返回 yaw、pitch、roll；其他值只返回 x、y、z。 |

成功回调的第一个参数直接是传感器数据对象，不额外包裹 `code`：

```javascript
{
  "x": 0.01,
  "y": -0.02,
  "z": 0.03,
  "yaw": 12.3,
  "pitch": -4.5,
  "roll": 1.2
}
```

每次数据回调至少包含 `x`、`y`、`z`（陀螺仪 rotation rate）。仅当 `orientation == "1"` 时增加 `yaw`、`pitch`、`roll`。

失败回调位于第二个参数 `error`，未定义统一 `code` 字段，例如：

```javascript
{ "message": "参数有误" }
{ "message": "设备不支持陀螺仪" }
{ "message": "获取数据异常" }
```

## 关闭陀螺仪

`params` 固定传空对象 `{}`。

```javascript
iqiyi.nativeCallback('Device', 'stopGyroscope', {}, function (data, error) {
  if (error) {
    console.warn(error.message)
    return
  }
  console.log('gyroscope stopped')
})
```

成功时停止陀螺仪和方向数据更新，回调不携带业务数据；根据 `error` 是否为空判断是否完成。没有可停止的陀螺仪实例时返回 `{ "message": "操作失败" }`。

## 约束

1. `openGyroscope` 是持续回调，收到一帧数据后不要注销监听或视为结束
2. 离开页面、结束玩法时调用 `stopGyroscope`
3. 不需要姿态角时不要传 `orientation: "1"`
4. 失败只根据 `error.message` 处理，不要假设存在统一 `code`
