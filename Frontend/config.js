// Frontend Configuration
// Backend API Base URL - Global variable
window.API_BASE_URL = 'http://localhost:5000';

// API Endpoints
window.API_ENDPOINTS = {
    HOME: '/',
    HEALTH: '/health',
    PACKAGE_INFO: '/package-info',
    ANALYZE_TEXT: '/analyze-text',
    ANALYZE_PRODUCT: '/analyze'
};

// Request timeout (milliseconds)
window.REQUEST_TIMEOUT = 180000; // 3 minutes

// Analysis parameters
window.DEFAULT_ANALYSIS_PARAMS = {
    max_items: 100,
    time_window: 30,
    subreddits: ['all'],
    min_score: 2,
    key_themes: []
};

console.log('[CONFIG] Loaded - API Base URL:', window.API_BASE_URL);
