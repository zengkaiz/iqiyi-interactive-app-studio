// One outstanding native ad per page, including across round changes.
let pendingAd = false;

export function createReviveOpportunity(restoreCheckpoint) {
  let eligible = true;

  function abandon() {
    eligible = false;
  }

  async function request() {
    if (!eligible) return 'expired';
    if (pendingAd) return 'busy';
    const bridge = window.iqiyi;
    if (window.self !== window.top || typeof bridge?.nativeCallback !== 'function') {
      return 'unavailable';
    }

    pendingAd = true;
    const code = await new Promise((resolve) => {
      try {
        bridge.nativeCallback('Ad', 'showRewardAdByH5Game', {}, (data) => resolve(data?.code));
      } catch {
        resolve('exception');
      }
    });
    pendingAd = false;
    if (!eligible) return 'expired';
    if (code === 1002) return 'incomplete';
    if (code === 1003) return 'load-failed';
    if (code !== 1001) return 'failed';

    eligible = false;
    restoreCheckpoint();
    return 'revived';
  }

  return { request, abandon };
}
