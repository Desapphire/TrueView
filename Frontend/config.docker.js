// Frontend Configuration for Docker
// Backend API Base URL - Uses nginx proxy
window.API_BASE_URL = '';  // Empty = same origin (nginx will proxy)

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

console.log('[CONFIG] Docker Mode - API proxied through nginx');
