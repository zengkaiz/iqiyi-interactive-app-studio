import test from 'node:test';
import assert from 'node:assert/strict';
import { createReviveOpportunity } from '../skills/iqiyi-interactive-app-studio/assets/rewarded-revive.js';

function setup() {
  const calls = [];
  globalThis.window = { iqiyi: { nativeCallback: (...args) => calls.push(args) } };
  window.self = window.top = window;
  return calls;
}

test('广告成功只恢复一次，连点和重复回调不重复发奖', async () => {
  const calls = setup();
  const round = { score: 0, lives: 0 };
  const opportunity = createReviveOpportunity(() => {
    round.score = 18;
    round.lives++;
  });
  const result = opportunity.request();
  assert.equal(await opportunity.request(), 'busy');
  assert.equal(calls.length, 1);
  assert.deepEqual(calls[0].slice(0, 3), ['Ad', 'showRewardAdByH5Game', {}]);
  calls[0][3]({ code: 1001 });
  calls[0][3]({ code: 1001 });
  assert.equal(await result, 'revived');
  assert.deepEqual(round, { score: 18, lives: 1 });
  assert.equal(await opportunity.request(), 'expired');
});

test('拒奖与异常保留资格，只有再次主动观看成功才恢复', async () => {
  const calls = setup();
  let revives = 0;
  const opportunity = createReviveOpportunity(() => revives++);
  for (const [code, status] of [[1002, 'incomplete'], [1003, 'load-failed'],
    ['exception', 'failed'], [-1, 'failed'], ['1001', 'failed'], [undefined, 'failed']]) {
    const result = opportunity.request();
    calls.at(-1)[3]({ code });
    assert.equal(await result, status);
    assert.equal(revives, 0);
  }
  const last = opportunity.request();
  calls.at(-1)[3]({ code: 1001 });
  assert.equal(await last, 'revived');
  assert.equal(revives, 1);
});

test('无回调时可离开，旧回调不影响新一轮', async () => {
  const calls = setup();
  let count = 0;
  const old = createReviveOpportunity(() => count++);
  const result = old.request();
  old.abandon();
  const fresh = createReviveOpportunity(() => count++);
  assert.equal(await fresh.request(), 'busy');
  calls[0][3]({ code: 1001 });
  assert.equal(await result, 'expired');
  assert.equal(count, 0);
  const retry = fresh.request();
  calls[1][3]({ code: 1001 });
  assert.equal(await retry, 'revived');
  assert.equal(count, 1);
});

test('普通浏览器、子 Frame 与 SDK 抛错时不发奖', async () => {
  setup();
  const opportunity = createReviveOpportunity(() => assert.fail('unexpected reward'));
  const bridge = window.iqiyi;
  delete window.iqiyi;
  assert.equal(await opportunity.request(), 'unavailable');
  window.iqiyi = bridge;
  window.top = {};
  assert.equal(await opportunity.request(), 'unavailable');
  window.top = window;
  window.iqiyi.nativeCallback = () => { throw new Error('SDK unavailable'); };
  assert.equal(await opportunity.request(), 'failed');
  assert.equal(await opportunity.request(), 'failed');
});
