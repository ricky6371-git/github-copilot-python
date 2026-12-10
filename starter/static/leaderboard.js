(function (root, factory) {
  const leaderboard = factory();
  root.SudokuLeaderboard = leaderboard;
  if (typeof module === 'object' && module.exports) {
    module.exports = leaderboard;
  }
})(globalThis, function () {
  const STORAGE_KEY = 'sudoku_leaderboard';
  const MAX_RECORDS = 10;
  const DIFFICULTIES = new Set(['easy', 'medium', 'hard']);

  function compareRecords(first, second) {
    return first.timeSeconds - second.timeSeconds
      || first.hintsUsed - second.hintsUsed
      || Date.parse(first.completedAt) - Date.parse(second.completedAt);
  }

  function isValidRecord(record) {
    return record !== null
      && typeof record === 'object'
      && typeof record.id === 'string'
      && typeof record.gameId === 'string'
      && record.gameId.length > 0
      && typeof record.name === 'string'
      && record.name.trim().length > 0
      && record.name.trim().length <= 30
      && Number.isInteger(record.timeSeconds)
      && record.timeSeconds >= 0
      && DIFFICULTIES.has(record.difficulty)
      && Number.isInteger(record.hintsUsed)
      && record.hintsUsed >= 0
      && typeof record.completedAt === 'string'
      && Number.isFinite(Date.parse(record.completedAt));
  }

  function sortAndLimit(records) {
    return records.slice().sort(compareRecords).slice(0, MAX_RECORDS);
  }

  function createLeaderboard({
    getStorage = () => globalThis.localStorage,
    createId = () => (
      `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`
    )
  } = {}) {
    function readRecords(storage) {
      const serializedRecords = storage.getItem(STORAGE_KEY);
      if (serializedRecords === null) {
        return {records: [], warning: null, error: null};
      }

      let parsedRecords;
      try {
        parsedRecords = JSON.parse(serializedRecords);
      } catch {
        return {
          records: [],
          warning: 'Saved leaderboard data was invalid and has been ignored.',
          error: null
        };
      }

      if (!Array.isArray(parsedRecords)) {
        return {
          records: [],
          warning: 'Saved leaderboard data was invalid and has been ignored.',
          error: null
        };
      }

      const records = parsedRecords.filter(isValidRecord);
      return {
        records: sortAndLimit(records),
        warning: records.length === parsedRecords.length
          ? null
          : 'Some invalid leaderboard records were ignored.',
        error: null
      };
    }

    function loadRecords() {
      try {
        return readRecords(getStorage());
      } catch {
        return {
          records: [],
          warning: null,
          error: 'Leaderboard storage is unavailable in this browser.'
        };
      }
    }

    function saveRecord(input) {
      if (!input || input.completed !== true) {
        return {
          ok: false,
          error: 'Only completed puzzles can be added to the leaderboard.'
        };
      }

      const name = typeof input.name === 'string' ? input.name.trim() : '';
      if (!name) {
        return {ok: false, error: 'Enter a player name.'};
      }
      if (name.length > 30) {
        return {ok: false, error: 'Player names must be 30 characters or fewer.'};
      }
      if (
        !Number.isInteger(input.timeSeconds)
        || input.timeSeconds < 0
        || !DIFFICULTIES.has(input.difficulty)
        || !Number.isInteger(input.hintsUsed)
        || input.hintsUsed < 0
        || typeof input.gameId !== 'string'
        || input.gameId.length === 0
      ) {
        return {ok: false, error: 'The completed game details are invalid.'};
      }

      const completedAt = input.completedAt;
      if (
        typeof completedAt !== 'string'
        || !Number.isFinite(Date.parse(completedAt))
      ) {
        return {ok: false, error: 'The completion timestamp is invalid.'};
      }

      let storage;
      try {
        storage = getStorage();
        const loaded = readRecords(storage);
        const existingRecord = loaded.records.find(
          record => record.gameId === input.gameId
        );
        if (existingRecord) {
          return {
            ok: true,
            duplicate: true,
            qualified: true,
            record: existingRecord,
            records: loaded.records,
            warning: loaded.warning
          };
        }

        const record = {
          id: createId(),
          gameId: input.gameId,
          name,
          timeSeconds: input.timeSeconds,
          difficulty: input.difficulty,
          hintsUsed: input.hintsUsed,
          completedAt
        };
        const records = sortAndLimit([...loaded.records, record]);
        const qualified = records.some(entry => entry.id === record.id);

        storage.setItem(STORAGE_KEY, JSON.stringify(records));

        return {
          ok: true,
          qualified,
          record,
          records,
          warning: loaded.warning
        };
      } catch {
        return {
          ok: false,
          error: 'Could not save the leaderboard in this browser.'
        };
      }
    }

    return {loadRecords, saveRecord};
  }

  return {createLeaderboard, STORAGE_KEY};
});
