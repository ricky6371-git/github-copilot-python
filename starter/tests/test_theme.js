const test = require('node:test');
const assert = require('node:assert/strict');

const {createThemeController, STORAGE_KEY} = require('../static/theme.js');

function createRootElement() {
  const attributes = new Map();
  return {
    attributes,
    setAttribute(name, value) {
      attributes.set(name, value);
    }
  };
}

function createStorage(initialTheme = null) {
  const values = new Map();
  if (initialTheme !== null) values.set(STORAGE_KEY, initialTheme);
  return {
    values,
    getItem(key) {
      return values.get(key) ?? null;
    },
    setItem(key, value) {
      values.set(key, value);
    }
  };
}

function createController({
  initialTheme,
  systemPreference = 'light',
  storage = createStorage(initialTheme),
  onSystemPreferenceChange
} = {}) {
  const rootElement = createRootElement();
  const controller = createThemeController({
    rootElement,
    getStorage: () => storage,
    getSystemPreference: () => systemPreference,
    subscribeToSystemPreference: listener => {
      if (onSystemPreferenceChange) onSystemPreferenceChange(listener);
      return () => {};
    }
  });
  return {controller, rootElement, storage};
}

test('prefers a valid stored theme and applies it before rendering', () => {
  const {controller, rootElement} = createController({
    initialTheme: 'dark',
    systemPreference: 'light'
  });

  assert.equal(controller.getTheme(), 'dark');
  assert.equal(rootElement.attributes.get('data-theme'), 'dark');
});

test('uses the system preference when there is no saved theme', () => {
  const {controller, rootElement} = createController({
    systemPreference: 'dark'
  });

  assert.equal(controller.getTheme(), 'dark');
  assert.equal(rootElement.attributes.get('data-theme'), 'dark');
});

test('ignores invalid stored values and falls back to the system preference', () => {
  const storage = createStorage('sepia');
  const {controller} = createController({storage, systemPreference: 'dark'});

  assert.equal(controller.getTheme(), 'dark');
});

test('toggles and persists theme without affecting unrelated app state', () => {
  const {controller, rootElement, storage} = createController();
  const gameState = {
    puzzle: [[1, 0]],
    elapsedSeconds: 42,
    hintsUsed: 2,
    difficulty: 'hard',
    leaderboard: ['existing result']
  };
  const result = controller.toggleTheme();

  assert.deepEqual(result, {theme: 'dark', persisted: true, error: null});
  assert.equal(rootElement.attributes.get('data-theme'), 'dark');
  assert.equal(storage.values.get(STORAGE_KEY), 'dark');
  assert.deepEqual(gameState, {
    puzzle: [[1, 0]],
    elapsedSeconds: 42,
    hintsUsed: 2,
    difficulty: 'hard',
    leaderboard: ['existing result']
  });
});

test('handles unavailable storage and invalid theme values gracefully', () => {
  const rootElement = createRootElement();
  const controller = createThemeController({
    rootElement,
    getStorage() {
      throw new Error('Storage disabled');
    },
    getSystemPreference: () => 'light'
  });

  const result = controller.setTheme('dark');
  assert.equal(result.theme, 'dark');
  assert.equal(result.persisted, false);
  assert.match(result.error, /could not be saved/i);
  assert.equal(rootElement.attributes.get('data-theme'), 'dark');
  assert.equal(controller.setTheme('sepia').theme, 'dark');
});

test('tracks system preference changes only before a user selects a theme', () => {
  let updateSystemPreference;
  const {controller, rootElement} = createController({
    onSystemPreferenceChange(listener) {
      updateSystemPreference = listener;
    }
  });

  updateSystemPreference('dark');
  assert.equal(controller.getTheme(), 'dark');
  controller.setTheme('light');
  updateSystemPreference('dark');
  assert.equal(controller.getTheme(), 'light');
  assert.equal(rootElement.attributes.get('data-theme'), 'light');
});

