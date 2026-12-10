const test = require('node:test');
const assert = require('node:assert/strict');

const {
  createLeaderboard,
  STORAGE_KEY
} = require('../static/leaderboard.js');

function createStorage(initialValue = null) {
  const values = new Map();
  if (initialValue !== null) values.set(STORAGE_KEY, initialValue);
  return {
    values,
    getItem(key) {
      return values.has(key) ? values.get(key) : null;
    },
    setItem(key, value) {
      values.set(key, value);
    }
  };
}

function validResult(overrides = {}) {
  return {
    completed: true,
    gameId: `game-${validResult.nextId++}`,
    name: 'Ada',
    timeSeconds: 120,
    difficulty: 'medium',
    hintsUsed: 1,
    completedAt: '2026-12-10T12:00:00.000Z',
    ...overrides
  };
}
validResult.nextId = 1;

function createTestLeaderboard(storage, id = 'record-id') {
  return createLeaderboard({
    getStorage: () => storage,
    createId: () => id
  });
}

test('saves completed games with trimmed names and required metadata', () => {
  const storage = createStorage();
  const leaderboard = createTestLeaderboard(storage);
  const result = leaderboard.saveRecord(validResult({name: ' Ada '}));

  assert.equal(result.ok, true);
  assert.equal(result.qualified, true);
  assert.equal(result.record.gameId, 'game-1');
  assert.deepEqual(result.record, {
    id: 'record-id',
    gameId: 'game-1',
    name: 'Ada',
    timeSeconds: 120,
    difficulty: 'medium',
    hintsUsed: 1,
    completedAt: '2026-12-10T12:00:00.000Z'
  });
  assert.equal(storage.values.has('sudoku_leaderboard'), true);
});

test('rejects incomplete or invalidly completed game submissions', () => {
  const leaderboard = createTestLeaderboard(createStorage());

  assert.equal(leaderboard.saveRecord(validResult({completed: false})).ok, false);
  assert.equal(leaderboard.saveRecord(validResult({timeSeconds: -1})).ok, false);
  assert.equal(leaderboard.saveRecord(validResult({difficulty: 'unknown'})).ok, false);
});

test('sorts by time and uses fewer hints to break equal-time ties', () => {
  const storage = createStorage();
  const first = createTestLeaderboard(storage, 'more-hints');
  const second = createTestLeaderboard(storage, 'fewer-hints');

  first.saveRecord(validResult({
    name: 'More hints',
    hintsUsed: 3,
    completedAt: '2026-12-10T12:00:00.000Z'
  }));
  second.saveRecord(validResult({
    name: 'Fewer hints',
    hintsUsed: 1,
    completedAt: '2026-12-10T12:01:00.000Z'
  }));
  const faster = createTestLeaderboard(storage, 'faster');
  faster.saveRecord(validResult({name: 'Faster', timeSeconds: 119}));

  assert.deepEqual(
    faster.loadRecords().records.map(record => record.name),
    ['Faster', 'Fewer hints', 'More hints']
  );
});

test('retains only the ten fastest records', () => {
  const storage = createStorage();
  for (let timeSeconds = 120; timeSeconds >= 110; timeSeconds--) {
    createTestLeaderboard(storage, `record-${timeSeconds}`).saveRecord(
      validResult({
        name: `Player ${timeSeconds}`,
        timeSeconds,
        completedAt: `2026-12-10T12:${String(timeSeconds % 60).padStart(2, '0')}:00.000Z`
      })
    );
  }

  const {records} = createTestLeaderboard(storage).loadRecords();
  assert.equal(records.length, 10);
  assert.equal(records[0].timeSeconds, 110);
  assert.equal(records[9].timeSeconds, 119);
});

test('writes at most ten valid records back to storage', () => {
  const records = Array.from({length: 12}, (_, index) => ({
    id: `existing-${index}`,
    gameId: `existing-game-${index}`,
    name: `Player ${index}`,
    timeSeconds: 100 + index,
    difficulty: 'easy',
    hintsUsed: 0,
    completedAt: `2026-12-10T12:00:${String(index).padStart(2, '0')}.000Z`
  }));
  const storage = createStorage(JSON.stringify(records));
  const result = createTestLeaderboard(storage, 'slower')
    .saveRecord(validResult({timeSeconds: 200}));

  assert.equal(result.qualified, false);
  assert.equal(JSON.parse(storage.values.get(STORAGE_KEY)).length, 10);
});

test('loads stored records after creating a new leaderboard instance', () => {
  const storage = createStorage();
  createTestLeaderboard(storage).saveRecord(validResult());

  const reopened = createTestLeaderboard(storage, 'another-id');
  assert.equal(reopened.loadRecords().records[0].name, 'Ada');
});

test('prevents duplicate submissions for the same completed game', () => {
  const storage = createStorage();
  const firstLeaderboard = createTestLeaderboard(storage, 'first-id');
  const game = validResult();

  assert.equal(firstLeaderboard.saveRecord(game).ok, true);
  const before = storage.values.get(STORAGE_KEY);
  const duplicate = createTestLeaderboard(storage, 'second-id')
    .saveRecord({...game, name: 'Another name'});

  assert.equal(duplicate.ok, true);
  assert.equal(duplicate.duplicate, true);
  assert.equal(duplicate.record.name, 'Ada');
  assert.equal(storage.values.get(STORAGE_KEY), before);
});

test('rejects empty names and names longer than 30 characters', () => {
  const leaderboard = createTestLeaderboard(createStorage());

  assert.equal(leaderboard.saveRecord(validResult({name: ' \t '})).ok, false);
  assert.equal(leaderboard.saveRecord(validResult({name: 'a'.repeat(31)})).ok, false);
});

test('ignores malformed and invalid localStorage data safely', () => {
  const malformed = createTestLeaderboard(createStorage('{not json'));
  assert.match(malformed.loadRecords().warning, /invalid/i);
  assert.deepEqual(malformed.loadRecords().records, []);

  const invalidRecords = createTestLeaderboard(createStorage('{"name":"bad"}'));
  assert.match(invalidRecords.loadRecords().warning, /invalid/i);
  assert.deepEqual(invalidRecords.loadRecords().records, []);
});

test('reports localStorage access failures without throwing', () => {
  const leaderboard = createLeaderboard({
    getStorage() {
      throw new Error('Storage access denied');
    }
  });

  assert.match(leaderboard.loadRecords().error, /unavailable/i);
  assert.equal(leaderboard.saveRecord(validResult()).ok, false);
});

test('reports localStorage write failures without throwing', () => {
  const leaderboard = createLeaderboard({
    getStorage: () => ({
      getItem: () => null,
      setItem() {
        throw new Error('Storage quota exceeded');
      }
    })
  });

  assert.match(leaderboard.saveRecord(validResult()).error, /could not save/i);
});

test('keeps player names as plain data for safe textContent rendering', () => {
  const storage = createStorage();
  const name = '<img src=x onerror=alert(1)>';
  const leaderboard = createTestLeaderboard(storage);

  assert.equal(leaderboard.saveRecord(validResult({name})).record.name, name);
  assert.equal(leaderboard.loadRecords().records[0].name, name);
});
