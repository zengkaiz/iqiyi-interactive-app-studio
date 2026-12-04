# 保存视频到相册

把已生成的 MP4 写入系统相册时，按顺序使用 `Media.createVideoSaveTask`、`Media.appendVideoChunk`、`Media.commitVideoSaveTask`。进度不确定时用 `Media.queryVideoSaveTask`。尚未提交时用 `Media.abortVideoSaveTask` 清理。最低版本 **17.10.0**（iOS / Android）。

同一任务只由一个调用流程推进。上一片成功后才发送下一片。H5 不单独申请保存权限，也不编排系统弹窗。

`create` 没有幂等标识。未收到回调时，不能断定任务没有创建，也不能编造 `taskId` 继续传输。`commit` 也没有幂等。只有紧邻的上一分片可以用完全相同的 `index` 和 `data` 重发。

## 使用前准备

页面需先引入爱奇艺 JSSDK：

```html
<script type="text/javascript" src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
```

JSSDK 加载完成后，通过全局对象 `window.iqiyi` 调用。

## Media.createVideoSaveTask

创建任务。未成功取得 `taskId` 前不要发送分片。

```javascript
iqiyi.nativeCallback('Media', 'createVideoSaveTask', {
  fileName: 'result.mp4',
  mimeType: 'video/mp4',
  totalBytes: videoBlob.size
}, function (data, error) {
  if (error) {
    console.warn(error.errorCode, error.message)
    return
  }
  console.log(data.taskId, data.chunkBytes, data.nextIndex)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| fileName | 否 | 相册展示文件名，必须以 `.mp4` 结尾。不传时由 Native 生成。 |
| mimeType | 否 | 默认 `video/mp4`，当前只支持 `video/mp4`。 |
| totalBytes | 是 | MP4 原始字节数，即 `blob.size`。必须大于 0，且不超过 104857600（100 MiB）。 |

成功回调：

```javascript
{
  "taskId": "1720000000000_123456",
  "chunkBytes": 262144,
  "nextIndex": 0,
  "receivedBytes": 0,
  "maxFileBytes": 104857600,
  "expiresAt": 1720000120000,
  "status": "writing"
}
```

| 字段 | 说明 |
| --- | --- |
| taskId | 后续接口必须原样传回。 |
| chunkBytes | 单片最大原始字节数，当前 262144（256 KiB）。最后一片可以更小。切片必须用这个返回值，不要在业务里写死分片大小。 |
| nextIndex | Native 当前期望的分片序号。 |
| receivedBytes | 已成功写入的原始字节数。 |
| maxFileBytes | Native 支持的最大视频大小。 |
| expiresAt | 任务过期时间，毫秒时间戳。每次成功追加分片后会刷新。 |
| status | 传输阶段为 `writing`。 |

未收到回调时停止自动重试。没有 `taskId` 时无法查询或取消这个未知任务。

## Media.appendVideoChunk

按 `chunkBytes` 切分后逐片追加。分片解码后的大小不能超过 `chunkBytes`。

```javascript
iqiyi.nativeCallback('Media', 'appendVideoChunk', {
  taskId: taskId,
  index: 0,
  data: base64,
  decodedBytes: chunkBlob.size
}, function (data, error) {
  if (error) {
    console.warn(error.errorCode, error.message)
    return
  }
  console.log(data.nextIndex, data.receivedBytes)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| taskId | 是 | `createVideoSaveTask` 返回的任务 ID。 |
| index | 是 | 分片序号，从 `0` 开始连续递增。 |
| data | 是 | 当前分片的纯 Base64，不能带 `data:video/mp4;base64,` 前缀。 |
| decodedBytes | 否 | 当前分片解码后的原始字节数，建议传 `chunkBlob.size`。Native 会做一致性校验。 |

成功回调字段与创建任务相同，`status` 仍为 `writing`。用返回的 `nextIndex` 和 `receivedBytes` 判断实际进度，不要只按本地已发送片数继续。

同一任务没有其他发送者、仍保留当前片原文、且尚未发送下一片时，可以用相同的 `index`、`data`、`decodedBytes` 重发紧邻的上一片。Native 会当成幂等重试，不会重复写入。重试不计入 `totalChunks`。限定重试次数，不要更换该片内容、跳片或并发发送。

回调不确定时，先 `queryVideoSaveTask`，再按下表处理：

| 查询结果 | 处理 |
| --- | --- |
| `writing`，`nextIndex` 仍是当前片，`receivedBytes` 未增加 | 当前片尚未写入，可重发同一个 index / data / decodedBytes |
| `writing`，`nextIndex` 已是下一片，`receivedBytes` 已加上本片长度 | 当前片已写入，直接发下一片 |
| `committing` | 停止发片，等待原来的提交结果 |
| 其他进度组合 | 停止，不要猜测偏移后继续拼接 |
| `TASK_NOT_FOUND` / `TASK_EXPIRED` | 原任务不能继续。若从未提交，可重新创建并从头传输 |

查询失败时不要自动重建。

## Media.queryVideoSaveTask

只查询状态，不代表保存，也不代表取消。

```javascript
iqiyi.nativeCallback('Media', 'queryVideoSaveTask', {
  taskId: taskId
}, function (data, error) {
  if (error) {
    console.warn(error.errorCode, error.message)
    return
  }
  console.log(data.status, data.nextIndex, data.receivedBytes)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| taskId | 是 | 要查询的任务 ID。 |

成功回调结构与追加分片相同。`status` 只有：

| 值 | 说明 |
| --- | --- |
| writing | 正在接收分片。 |
| committing | 分片已传完，正在通过系统媒体服务保存。 |

已发出 commit 后，查到 `committing` 只表示仍在保存。查到 `writing` 也不能排除原 commit 还在派发，不要据此再次提交。查到 `TASK_NOT_FOUND` 或 `TASK_EXPIRED` 不能判断保存失败。查询失败不改变原调用是否已经执行。可以稍后再次查询，不要无限轮询，也不要因查询失败自动重建或重新保存。

## Media.commitVideoSaveTask

全部分片传输完成后提交。Native 校验文件大小、分片数量和 MP4 文件头，通过后保存到相册。

```javascript
iqiyi.nativeCallback('Media', 'commitVideoSaveTask', {
  taskId: taskId,
  totalChunks: totalChunks,
  totalBytes: videoBlob.size
}, function (data, error) {
  if (error) {
    console.warn(error.errorCode, error.message)
    return
  }
  console.log(data.taskId, data.savedBytes)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| taskId | 是 | `createVideoSaveTask` 返回的任务 ID。 |
| totalChunks | 是 | 实际发送的不同分片总数。重试不计入。 |
| totalBytes | 否 | 完整视频原始字节数。传入时必须与创建任务时的 `totalBytes` 一致。 |

iOS 成功回调不返回 `assetUri`：

```javascript
{
  "taskId": "1720000000000_123456",
  "savedBytes": 1128375
}
```

用 commit 成功回调判断 iOS 保存成功。不要把 `assetUri` 当作 iOS 播放或读取地址。提交成功、用户取消或保存失败后，Native 都会清理任务和临时文件，原 `taskId` 不能继续使用。

commit 结果不确定时：

- 成功回调：保存成功，不再提交。
- 返回已定义的明确失败：按错误表结束，或由用户重新发起。
- 未收到回调、本地等待超时、未知错误：结果不确定。不要自动重发 commit，不要自动创建新任务重存。
- 此时 query 为 `committing`：仍在保存，不说明成功或失败。
- 此时 query 为 `writing`：不能排除原 commit 还在处理，不要自动再次提交。
- 此时 query 为任务不存在：可能已经成功并清理，也可能失败并清理。提示用户先检查相册，避免重复保存。

没有约定重复 commit 幂等，也没有完成结果保留接口。本地等待超时不是 Native 取消或保存失败。

## Media.abortVideoSaveTask

只在尚未发出 commit 时，用来终止任务并删除临时文件。

```javascript
iqiyi.nativeCallback('Media', 'abortVideoSaveTask', {
  taskId: taskId
}, function (data, error) {
  if (error) {
    console.warn(error.errorCode, error.message)
    return
  }
  console.log(data.aborted)
})
```

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| taskId | 是 | 要取消的任务 ID。 |

成功回调：

```javascript
{
  "taskId": "1720000000000_123456",
  "aborted": true
}
```

`aborted: true` 表示找到任务并完成清理。`false` 只表示任务已经不存在。对已取消或不存在的任务再次调用不影响其他任务。发起 abort、页面关闭或本地超时，都不等于已经撤销系统保存。已处于 `committing` 时按 `TASK_COMMITTING` 处理并等待原提交，不要持续重试取消。

## 调用顺序

业务进行中禁用保存按钮，避免重复创建任务。`append` 成功只表示分片已接收，只有 `commit` 成功才表示保存成功。

```javascript
iqiyi.nativeCallback('Media', 'createVideoSaveTask', {
  fileName: 'result.mp4',
  totalBytes: videoBlob.size
}, function (created, createError) {
  if (createError) return
  const taskId = created.taskId
  const chunk = videoBlob.slice(0, created.chunkBytes)
  iqiyi.nativeCallback('Media', 'appendVideoChunk', {
    taskId: taskId,
    index: 0,
    data: chunkBase64,
    decodedBytes: chunk.size
  }, function (progress, appendError) {
    if (appendError) return
    iqiyi.nativeCallback('Media', 'commitVideoSaveTask', {
      taskId: taskId,
      totalChunks: progress.nextIndex,
      totalBytes: videoBlob.size
    }, function (saved, commitError) {
      if (commitError) return
      console.log(saved.savedBytes)
    })
  })
})
```

多片时用每次返回的 `nextIndex` 和 `receivedBytes` 切下一片，直到传完再 commit。commit 已发出后的错误不能自动 abort，也不能再 commit。尚未提交时可以用 abort 清理，清理失败不能覆盖原来的业务错误。

## 错误码（暂定）

失败走 `callback(null, error)`。用 `errorCode` 判断，不要匹配 `message` 文案。

```javascript
{
  "errorCode": "CHUNK_OUT_OF_ORDER",
  "message": "分片序号与当前任务进度不一致"
}
```

| errorCode | 含义 | 处理 |
| --- | --- | --- |
| API_NOT_SUPPORTED | 当前环境不支持该接口 | 提示不支持，不要原样自动重试 |
| INVALID_PARAMS | 参数无效 | 修正后再调用。create 不创建任务。commit 返回此码表示尚未开始系统保存 |
| FILE_TOO_LARGE | `totalBytes` 超过上限 | 缩小视频后由用户重新发起 |
| UNSUPPORTED_VIDEO | 格式或内容不支持 | 更换有效 MP4。不要反复提交同一文件 |
| TASK_NOT_FOUND | `taskId` 不存在 | 提交前可重新创建并从头传。提交后只能视为结果未知 |
| TASK_EXPIRED | 任务已过期 | 提交前可重新创建。提交后不能单凭此码判断相册没有保存 |
| CHUNK_OUT_OF_ORDER | 分片序号与进度不符 | 任务仍是 `writing`。查询后按追加分片的恢复表处理 |
| CHUNK_CONTENT_MISMATCH | 同序号重试的内容不同 | 停止自动恢复。取消任务后由用户重新发起 |
| INVALID_CHUNK | Base64 非法、片过大或 `decodedBytes` 不一致 | 修正当前片，仍用当前期望序号发送。不要原样无限重试 |
| FILE_SIZE_MISMATCH | 总字节数或分片数不符 | 任务结束。检查 `totalChunks` 是否把重试算进去、`totalBytes` 是否一致 |
| TASK_COMMITTING | 任务已在保存中 | 停止追加、提交和取消，等待原 commit |
| PERMISSION_DENIED | Native 无法获得保存权限 | 提示无法保存。不要立即循环调用 |
| SAVE_CANCELLED | 本次保存已取消 | 结束流程，不要自动重新保存 |
| INSUFFICIENT_STORAGE | 空间不足 | 提示后由用户释放空间再发起 |
| WRITE_FAILED | 临时数据写入失败 | 任务终止，不要继续追加 |
| SAVE_FAILED | 系统明确报告保存失败 | 提示失败。不要自动重复提交 |

未识别错误停止自动恢复。commit 已发出后，未知错误不能解释成相册里肯定没有这份视频。

## 约束

1. 只保存 MP4。`totalBytes` 大于 0 且不超过 100 MiB
2. 分片大小用创建任务返回的 `chunkBytes`，Base64 不要带 data URL 前缀
3. 同一任务串行发送。只有紧邻上一片可以原样重发
4. `create` 和 `commit` 都不自动重试。没有回调时不要编造 `taskId`
5. commit 发出后结果不确定时，不要自动重存，也不要把任务不存在当成确定失败
6. abort 只用于尚未提交的任务。`committing` 时不要取消
7. iOS 成功回调没有 `assetUri`，以 `savedBytes` 和成功回调判断保存完成
8. 页面刷新或关闭后不恢复旧任务
