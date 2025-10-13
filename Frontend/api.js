// API Helper Functions
// Centralized API communication layer

// API call wrapper with error handling
async function apiCall(endpoint, options = {}) {
    const url = `${window.API_BASE_URL}${endpoint}`;
    
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || `HTTP ${response.status}: ${response.statusText}`);
        }
        
        return { success: true, data, status: response.status };
        
    } catch (error) {
        console.error(`[API ERROR] ${endpoint}:`, error);
        return { success: false, error: error.message };
    }
}

// Health check
async function checkHealth() {
    return await apiCall('/health', { method: 'GET' });
}

// Get package info
async function getPackageInfo() {
    return await apiCall('/package-info', { method: 'GET' });
}

// Analyze text sentiment - Using /analyze endpoint (same as product search)
async function analyzeText(text, category = 'general') {
    return await apiCall('/analyze', {
        method: 'POST',
        body: JSON.stringify({
            product_name: text,
            max_items: 50,
            time_window: 7,
            subreddits: ['all'],
            min_score: 1
        })
    });
}

// Analyze product from Reddit
async function analyzeProduct(productName, params = {}) {
    const requestBody = {
        product_name: productName,
        max_items: params.max_items || 100,
        time_window: params.time_window || 30,
        subreddits: params.subreddits || ['all'],
        min_score: params.min_score || 2,
        key_themes: params.key_themes || []
    };
    
    return await apiCall('/analyze', {
        method: 'POST',
        body: JSON.stringify(requestBody)
    });
}

// Get list of all saved results
async function listResults() {
    return await apiCall('/results', { method: 'GET' });
}

// Get specific result by filename
async function getResult(filename) {
    return await apiCall(`/results/${filename}`, { method: 'GET' });
}

// Get latest result
async function getLatestResult() {
    return await apiCall('/results/latest', { method: 'GET' });
}

// Export functions
if (typeof window !== 'undefined') {
    window.API = {
        checkHealth,
        getPackageInfo,
        analyzeText,
        analyzeProduct,
        listResults,
        getResult,
        getLatestResult
    };
}
