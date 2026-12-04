# 本地存储

轻应用本地存储接口。对外名称为 `Storage.get` 和 `Storage.set`，接口能力支持版本为 **17.9.2**。

本能力用来替代浏览器 `localStorage`。高版本（17.9.2+）以 Native Storage 作为主存储，不要再把 `localStorage` 当主存储。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用存储 API。

# 注意

接口使用现有异步沙箱 Bridge 调用，**不等同于**浏览器 `localStorage` 的同步 API。业务侧应统一走异步回调，不要按同步 `localStorage` 写法调用 Native Storage。

# 低版本兼容

Native Storage 仅 **17.9.2** 起支持，接入时必须兼容低版本：

- **不要**用 `iqiyi.nativeCallback` 是否存在判断 Storage 能力。低版本同样有 Bridge，只是不支持 `Storage.get` / `Storage.set`。
- 有 `nativeCallback` 时直接调用 `Storage.get` / `Storage.set`。调用抛错或回调 `error`：视为不支持，降级 `localStorage`。
- `Storage.get` 成功且 `value` 非空：用 Native 值。成功但 `value` 为空：再读 `localStorage`（低版本升级兼容）。
- `Storage.set` 成功则只写 Storage；抛错或 `error` 再写 `localStorage`。
- 没有 `nativeCallback`（普通浏览器）无法发起 Bridge 调用，只能走 `localStorage`。这只是调用前置条件，不等于已检测到 Storage 能力。

读路径：

1. 没有 `nativeCallback` → `localStorage.getItem(key)`
2. 调用 `Storage.get`，抛错或 `error` → `localStorage.getItem(key)`
3. `Storage.get` 成功且 `value` 非空 → 返回该值
4. `Storage.get` 成功但 `value` 为空 → `localStorage.getItem(key)`，兼容升级前写入的旧数据

封装时低版本回调形态与 Storage 对齐为 `{ value: string }`，避免业务侧再分同步 / 异步两套。

```javascript
function getStorage(key, callback) {
  function fromLocal() {
    var value = '';
    try {
      value = window.localStorage.getItem(key) || '';
    } catch (e) {}
    callback({ value: value });
  }

  if (typeof window.iqiyi !== 'object' || typeof window.iqiyi.nativeCallback !== 'function') {
    fromLocal();
    return;
  }

  try {
    iqiyi.nativeCallback('Storage', 'get', { key: key }, function (data, error) {
      if (error) {
        fromLocal();
        return;
      }
      if (data && data.value) {
        callback({ value: data.value });
        return;
      }
      fromLocal();
    });
  } catch (e) {
    fromLocal();
  }
}

function setStorage(key, value, callback) {
  function toLocal() {
    try {
      window.localStorage.setItem(key, value);
    } catch (e) {}
    callback({ value: value });
  }

  if (typeof window.iqiyi !== 'object' || typeof window.iqiyi.nativeCallback !== 'function') {
    toLocal();
    return;
  }

  try {
    iqiyi.nativeCallback('Storage', 'set', {
      key: key,
      value: value
    }, function (data, error) {
      if (error) {
        toLocal();
        return;
      }
      callback(data);
    });
  } catch (e) {
    toLocal();
  }
}
```

# Storage.get

调用方式:

```javascript
iqiyi.nativeCallback('Storage', 'get', { key: '<storage-key>' }, function (data, error) {
  // data: { value: '<storage-value>' }
});
```

参数:

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| key | 是 | 业务存储键。字段类型、最大长度待确认。 |

返回值：成功时 `data` 为 `{ value: '<storage-value>' }`；目标 key 不存在时返回 `{ value: '' }`。

# Storage.set

调用方式:

```javascript
iqiyi.nativeCallback('Storage', 'set', {
  key: '<storage-key>',
  value: '<storage-value>'
}, function (data, error) {
  // data: { value: '<storage-value>' }
});
```

参数:

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| key | 是 | 业务存储键。 |
| value | 是 | 待写入的业务数据；字段类型和大小限制待确认。 |

返回值：成功时 `data` 为 `{ value: '<storage-value>' }`，其中 `value` 为本次成功写入的字符串。
