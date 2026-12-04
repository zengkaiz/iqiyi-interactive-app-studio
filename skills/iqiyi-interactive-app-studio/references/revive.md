# 把复活接到真实的中断点

在玩法方案里写清触发条件、保存哪些状态、恢复位置、机会次数，以及失败或放弃后的去向。默认一轮最多一次成功复活，可随玩法调整。一次机会应让用户拿回具体进展。例如节奏挑战从本小节开头继续，保留前面得分；剧情挑战回到最后一个分支；创作工具保留正常编辑和撤销，并可提供一次恢复已放弃方案、继续制作的机会。按钮写明实际效果，例如“看广告，从本小节继续”。旁边提供“结束挑战”或“重新开始”。

## 接入

先读[官方激励广告规范](official/references/ad.md)。入口页按顺序加载官方 SDK 和业务代码，在受支持的主 Frame 内由用户点击触发。手册列出的广告最低版本为 iOS 17.9.2、Android 17.9.0。[开发手册 · 激励广告](https://pages.iqiyi.com/up/interactive-app.html#s3-2)

把[复活模块](../assets/rewarded-revive.js)复制到构建目录 `js/`，业务代码通过 ES module 导入。先取一个不会随后续操作变化的检查点。中断时暂停计时、输入和未完成的动画；恢复时清理导致上次失败的临时状态。下面是接线方式，`round`、`render`、`resumeFrom` 等用项目已有的状态和函数实现。

```html
<script src="https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js"></script>
<script type="module" src="js/app.js"></script>
```

```js
import { createReviveOpportunity } from './rewarded-revive.js';

// 每轮状态包含 remainingRevives，默认初始值 1。
function openRevive(round, checkpoint) {
  if (round.remainingRevives <= 0) return showResult(round);
  const opportunity = createReviveOpportunity(() => {
    round.remainingRevives -= 1;
    resumeFrom(round, checkpoint);
    render(round);
  });

  // 在页面卸载、重开、返回或改为结算时，统一调用此清理函数。
  round.leaveRevive = opportunity.abandon;
  showChoices({
    watch: async () => {
      disableWatchButton();
      const result = await opportunity.request();
      if (currentRound !== round || result === 'expired' || result === 'revived') return;
      showReviveStatus(result); // 明确“未看完”或“广告暂不可用”，保留免广告出口。
      enableWatchButton();
    },
    finish: () => {
      opportunity.abandon();
      showResult(round);
    }
  });
}
```

真实发奖只接受数值 1001。1002 为未获激励，1003 为加载失败；异常、未知码和缺少 Bridge 均不发奖。一次机会对象只发一次奖，离开后调用 `abandon()` 使迟到回调失效。所有实例共用在途广告锁。等待回调时保留免广告退出；若一直没有回调，允许用户结算或开始新一轮，不能因本地超时自行发奖、解锁旧请求或自动重试。已明确返回失败后可由用户主动重试。

## 验收路径

| 操作 | 应观察到的结果 |
| --- | --- |
| 失败后选择看完广告 | 回到约定的检查点，恢复前后分数和道具正确，只消费一次复活 |
| 提前关闭、加载失败、抛错、未知码 | 无奖励，保留本轮资格，能结算或重新开始 |
| 连点、重复回调 | 至多一条在途请求，恢复和计次只发生一次 |
| 等待中重开新一轮，旧回调随后成功 | 新一轮不变；旧请求返回前不能发起第二个广告 |
| 无 SDK、无回调、切后台后返回 | 能免费离开或重开，计时与音频没有悄悄推进 |
| 成功复活后再次失败 | 按本轮剩余次数展示恰当的结果或复活选项 |

本地用测试替身驱动回调并核对真实状态变化。真机再验证原生广告展示、返回时机、声音恢复与失败出口。
