(function (root, factory) {
  const themeModule = factory();
  root.SudokuTheme = themeModule;
  if (typeof module === 'object' && module.exports) {
    module.exports = themeModule;
  }

  if (root.document) {
    root.SudokuThemeController = themeModule.createThemeController({
      rootElement: root.document.documentElement,
      getStorage: () => root.localStorage,
      getSystemPreference: () => (
        root.matchMedia?.('(prefers-color-scheme: dark)').matches
          ? 'dark'
          : 'light'
      ),
      subscribeToSystemPreference: listener => {
        const mediaQuery = root.matchMedia?.(
          '(prefers-color-scheme: dark)'
        );
        if (!mediaQuery) return () => {};

        const handleChange = event => {
          listener(event.matches ? 'dark' : 'light');
        };
        if (typeof mediaQuery.addEventListener === 'function') {
          mediaQuery.addEventListener('change', handleChange);
          return () => mediaQuery.removeEventListener('change', handleChange);
        }

        mediaQuery.addListener(handleChange);
        return () => mediaQuery.removeListener(handleChange);
      }
    });
  }
})(globalThis, function () {
  const STORAGE_KEY = 'sudoku_theme';
  const THEMES = new Set(['light', 'dark']);

  function createThemeController({
    rootElement,
    getStorage = () => globalThis.localStorage,
    getSystemPreference = () => 'light',
    subscribeToSystemPreference = () => () => {}
  }) {
    let userPreference = null;
    let theme = 'light';

    try {
      const savedTheme = getStorage().getItem(STORAGE_KEY);
      if (THEMES.has(savedTheme)) userPreference = savedTheme;
    } catch {
      // Storage can be disabled; theme selection still works for this visit.
    }

    function applyTheme(nextTheme) {
      theme = nextTheme;
      rootElement.setAttribute('data-theme', theme);
    }

    function getValidSystemPreference() {
      const preference = getSystemPreference();
      return THEMES.has(preference) ? preference : 'light';
    }

    applyTheme(userPreference || getValidSystemPreference());

    function setTheme(nextTheme) {
      if (!THEMES.has(nextTheme)) {
        return {theme, persisted: false, error: 'Invalid theme selection.'};
      }

      userPreference = nextTheme;
      applyTheme(nextTheme);

      try {
        getStorage().setItem(STORAGE_KEY, nextTheme);
        return {theme, persisted: true, error: null};
      } catch {
        return {
          theme,
          persisted: false,
          error: 'Theme changed, but the preference could not be saved.'
        };
      }
    }

    function toggleTheme() {
      return setTheme(theme === 'dark' ? 'light' : 'dark');
    }

    const unsubscribe = subscribeToSystemPreference(systemTheme => {
      if (userPreference === null && THEMES.has(systemTheme)) {
        applyTheme(systemTheme);
      }
    });

    return {
      getTheme: () => theme,
      setTheme,
      toggleTheme,
      destroy: unsubscribe
    };
  }

  return {createThemeController, STORAGE_KEY};
});
