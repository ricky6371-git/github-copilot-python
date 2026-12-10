(function (root, factory) {
  const timer = factory();
  root.SudokuTimer = timer;
  if (typeof module === 'object' && module.exports) {
    module.exports = timer;
  }
})(globalThis, function () {
  function formatElapsedTime(totalSeconds) {
    const seconds = Math.max(0, Math.floor(totalSeconds));
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const remainingSeconds = seconds % 60;

    if (hours > 0) {
      return [
        String(hours).padStart(2, '0'),
        String(minutes).padStart(2, '0'),
        String(remainingSeconds).padStart(2, '0')
      ].join(':');
    }

    return [
      String(minutes).padStart(2, '0'),
      String(remainingSeconds).padStart(2, '0')
    ].join(':');
  }

  function createTimer({
    onTick = () => {},
    now = () => performance.now(),
    schedule = (callback, delay) => setInterval(callback, delay),
    cancel = intervalId => clearInterval(intervalId),
    intervalDelay = 250
  } = {}) {
    let startedAt = null;
    let elapsedSeconds = 0;
    let intervalId = null;
    let completionTimeSeconds = null;

    function updateElapsedTime() {
      elapsedSeconds = Math.floor((now() - startedAt) / 1000);
      onTick(elapsedSeconds);
    }

    function clearIntervalIfRunning() {
      if (intervalId !== null) {
        cancel(intervalId);
        intervalId = null;
      }
    }

    return {
      start() {
        if (intervalId !== null || completionTimeSeconds !== null) return false;
        startedAt = now() - elapsedSeconds * 1000;
        updateElapsedTime();
        intervalId = schedule(updateElapsedTime, intervalDelay);
        return true;
      },
      stop() {
        if (completionTimeSeconds !== null) return completionTimeSeconds;
        if (intervalId === null) return elapsedSeconds;

        updateElapsedTime();
        clearIntervalIfRunning();
        completionTimeSeconds = elapsedSeconds;
        return completionTimeSeconds;
      },
      reset() {
        clearIntervalIfRunning();
        startedAt = null;
        elapsedSeconds = 0;
        completionTimeSeconds = null;
        onTick(elapsedSeconds);
      },
      isRunning() {
        return intervalId !== null;
      },
      getElapsedSeconds() {
        if (intervalId !== null) {
          return Math.floor((now() - startedAt) / 1000);
        }
        return elapsedSeconds;
      },
      getCompletionTimeSeconds() {
        return completionTimeSeconds;
      }
    };
  }

  return {createTimer, formatElapsedTime};
});
