const test = require('node:test');
const assert = require('node:assert/strict');

const {createTimer, formatElapsedTime} = require('../static/timer.js');

function createFakeTimer() {
  let currentTime = 0;
  let nextIntervalId = 0;
  let intervalStarts = 0;
  const intervals = new Map();
  const cancelledIntervals = [];
  const ticks = [];
  const timer = createTimer({
    now: () => currentTime,
    onTick: seconds => ticks.push(seconds),
    schedule: callback => {
      const intervalId = nextIntervalId++;
      intervalStarts += 1;
      intervals.set(intervalId, callback);
      return intervalId;
    },
    cancel: intervalId => {
      intervals.delete(intervalId);
      cancelledIntervals.push(intervalId);
    }
  });

  return {
    timer,
    ticks,
    intervals,
    cancelledIntervals,
    get intervalStarts() {
      return intervalStarts;
    },
    advance(milliseconds) {
      currentTime += milliseconds;
      for (const callback of intervals.values()) callback();
    }
  };
}

test('timer starts at zero and is stopped before starting', () => {
  const {timer} = createFakeTimer();

  assert.equal(timer.getElapsedSeconds(), 0);
  assert.equal(timer.isRunning(), false);
  assert.equal(timer.getCompletionTimeSeconds(), null);
});

test('formats elapsed seconds as MM:SS and HH:MM:SS', () => {
  assert.equal(formatElapsedTime(0), '00:00');
  assert.equal(formatElapsedTime(65), '01:05');
  assert.equal(formatElapsedTime(3599), '59:59');
  assert.equal(formatElapsedTime(3600), '01:00:00');
  assert.equal(formatElapsedTime(3661), '01:01:01');
});

test('uses elapsed timestamps rather than accumulating interval ticks', () => {
  const {timer, advance} = createFakeTimer();

  timer.start();
  advance(1250);
  advance(2730);

  assert.equal(timer.getElapsedSeconds(), 3);
  assert.equal(timer.stop(), 3);
});

test('starting repeatedly creates only one interval', () => {
  const fakeTimer = createFakeTimer();

  assert.equal(fakeTimer.timer.start(), true);
  assert.equal(fakeTimer.timer.start(), false);
  assert.equal(fakeTimer.intervalStarts, 1);
  assert.equal(fakeTimer.timer.isRunning(), true);
});

test('reset clears the interval and returns elapsed time to zero', () => {
  const {timer, advance, cancelledIntervals} = createFakeTimer();

  timer.start();
  advance(2500);
  timer.reset();

  assert.equal(timer.isRunning(), false);
  assert.equal(timer.getElapsedSeconds(), 0);
  assert.equal(timer.getCompletionTimeSeconds(), null);
  assert.deepEqual(cancelledIntervals, [0]);
});

test('completion time is recorded once and stop is idempotent', () => {
  const {timer, advance} = createFakeTimer();

  timer.start();
  advance(42800);
  assert.equal(timer.stop(), 42);
  advance(10000);

  assert.equal(timer.stop(), 42);
  assert.equal(timer.getCompletionTimeSeconds(), 42);
  assert.equal(timer.isRunning(), false);
  assert.equal(timer.start(), false);
});
