# 地理位置

需要展示用户所在城市或地区时，使用 `Location.getCurrentLocation`。最低版本 **17.9.5**（iOS / Android）。

Native 优先使用已有城市信息；没有可用城市信息时再拉取城市结果。该接口不向 H5 返回原始经纬度，H5 也不能通过该 JS 传入经纬度。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。按需申请，用户拒绝时应用仍应可运行。

## 调用方式

`params` 无业务参数，固定传空对象 `{}`。该接口为一次性回调。

```javascript
iqiyi.nativeCallback('Location', 'getCurrentLocation', {}, function (data, error) {
  if (error) {
    console.warn('获取城市信息失败', error.errorCode, error.message)
    return
  }
  console.log(data.data.country, data.data.province, data.data.city)
})
```

## 成功回调

结果位于第一个参数 `data`，第二个参数为空：

```javascript
{
  "code": 0,
  "data": {
    "country": "中国",
    "province": "北京市",
    "city": "北京市"
  }
}
```

`data.data` 只包含 `country`、`province`、`city` 三个字段。

## 失败回调

定位权限或城市信息读取失败时，错误位于第二个参数 `error`：

```javascript
{
  "code": -1,
  "errorCode": "LOCATION_FAILED",
  "message": "获取城市信息失败"
}
```

本接口不另行定义其他定位业务错误码。

## 约束

1. 只读取 `country`、`province`、`city`，不要解析经纬度或其它未约定字段
2. 不要向该接口传入经纬度
3. 失败只认 `errorCode` 为 `LOCATION_FAILED`，不要自造其它错误码分支
4. 拒绝定位时降级展示，不要因此阻断应用启动
