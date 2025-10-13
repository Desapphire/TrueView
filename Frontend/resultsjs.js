// Results page specific JavaScript

// Load detailed analysis data on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('[RESULTS] Page loaded');
    
    // Check if coming from dashboard with product parameter
    const urlParams = new URLSearchParams(window.location.search);
    const productName = urlParams.get('product');
    
    console.log('[RESULTS] Product parameter:', productName);
    
    if (productName) {
        // Analyze product from Reddit
        console.log('[RESULTS] Starting product analysis...');
        analyzeProduct(productName);
    } else {
        // Load detailed analysis from localStorage
        console.log('[RESULTS] Loading from localStorage...');
        loadDetailedAnalysis();
        
        // Also try to load product analysis if available
        const productAnalysis = localStorage.getItem('productAnalysis');
        if (productAnalysis) {
            try {
                const data = JSON.parse(productAnalysis);
                console.log('[RESULTS] Found product analysis in localStorage');
                displayProductAnalysis(data);
            } catch (e) {
                console.error('[RESULTS] Error loading product analysis:', e);
            }
        } else {
            // Try to load latest result from backend
            loadLatestFromBackend();
        }
    }
});

// Load latest result from backend API
async function loadLatestFromBackend() {
    try {
        console.log('[RESULTS] Attempting to load latest result from backend...');
        const response = await fetch(`${window.API_BASE_URL}/results/latest`);
        
        if (response.ok) {
            const data = await response.json();
            console.log('[RESULTS] Loaded latest result from backend');
            displayProductAnalysis(data);
        } else {
            console.log('[RESULTS] No saved results available');
        }
    } catch (error) {
        console.log('[RESULTS] Could not load from backend:', error.message);
    }
}

// Analyze product from Reddit - EXACT CLI FORMAT
async function analyzeProduct(productName) {
    console.log("="+"=".repeat(69));
    console.log(`[SEARCH] Searching for product: ${productName}`);
    console.log("="+"=".repeat(69));
    console.log("\n[INFO] This may take 30-60 seconds to collect and analyze Reddit data...");
    
    // Show loading alert matching CLI
    alert(`[SEARCH] Searching for product: ${productName}\n\n[INFO] This may take 30-60 seconds to collect and analyze Reddit data...\n\nClick OK to continue.`);
    
    try {
        const response = await fetch(`${window.API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                product_name: productName,
                max_items: 100,
                time_window: 30,
                subreddits: ['all'],
                min_score: 2
            }),
            timeout: 180000
        });
        
        if (response.status_code === 404) {
            console.log(`\n[ERROR] No data found for '${productName}'`);
            console.log("[TIP] Try:");
            console.log("   - Using a shorter product name");
            console.log("   - Checking if the product has Reddit discussions");
            console.log("   - Increasing max_items or time_window");
            
            alert(`[ERROR] No data found for '${productName}'\n\n[TIP] Try:\n   - Using a shorter product name\n   - Checking if the product has Reddit discussions\n   - Increasing max_items or time_window`);
            return;
        }
        
        if (!response.ok) {
            const error = await response.json();
            const errorMsg = error.error || 'Unknown error';
            console.log(`\n[ERROR] ${errorMsg}`);
            alert(`[ERROR] ${errorMsg}`);
            throw new Error(errorMsg);
        }
        
        const data = await response.json();
        
        if (!data.success) {
            console.log(`\n[ERROR] Analysis failed: ${data.error || 'Unknown error'}`);
            alert(`[ERROR] Analysis failed: ${data.error || 'Unknown error'}`);
            return;
        }
        
        // Store product analysis
        localStorage.setItem('productAnalysis', JSON.stringify(data));
        
        // Display results in console - EXACT CLI FORMAT
        logCliFormatResults(data);
        
        // Display results in UI
        displayProductAnalysis(data);
        
        // Show success alert matching CLI
        alert(`[SUCCESS] ANALYSIS COMPLETE\n\nProduct: ${data.product}\nSample Size: ${data.analysis.meta.sample_size} items\n\nCheck console for detailed output.`);
        
    } catch (error) {
        if (error.name === 'TypeError' && error.message.includes('fetch')) {
            console.log("\n[ERROR] Cannot connect to backend API.");
            console.log("[TIP] Make sure the backend server is running:");
            console.log("   python start_backend.py");
            
            alert("[ERROR] Cannot connect to backend API.\n\n[TIP] Make sure the backend server is running:\n   python start_backend.py");
        } else {
            console.error(`\n[ERROR] Unexpected error: ${error}`);
            console.error(error);
            
            alert(`[ERROR] Unexpected error: ${error.message}\n\nCheck console for details.`);
        }
    }
}

// Log results in exact CLI format
function logCliFormatResults(data) {
    const analysis = data.analysis;
    const summary = analysis.summary;
    const dist = summary.overall_sentiment_distribution;
    
    console.log("\n" + "="+"=".repeat(69));
    console.log("[SUCCESS] ANALYSIS COMPLETE");
    console.log("="+"=".repeat(69));
    console.log(`\n[PRODUCT] ${data.product}`);
    console.log(`\n[SAMPLE SIZE] ${analysis.meta.sample_size} items analyzed`);
    
    const total = dist.positive + dist.neutral + dist.negative;
    if (total > 0) {
        console.log(`\n[SENTIMENT DISTRIBUTION]`);
        console.log(`   Positive: ${dist.positive} (${(dist.positive/total*100).toFixed(1)}%)`);
        console.log(`   Neutral:  ${dist.neutral} (${(dist.neutral/total*100).toFixed(1)}%)`);
        console.log(`   Negative: ${dist.negative} (${(dist.negative/total*100).toFixed(1)}%)`);
        console.log(`   Avg Score: ${summary.avg_sentiment_score.toFixed(3)}`);
    }
    
    if (summary.themes && summary.themes.length > 0) {
        console.log(`\n[TOP THEMES]`);
        summary.themes.slice(0, 5).forEach(theme => {
            console.log(`   - ${theme.name}: ${theme.volume} mentions`);
        });
    }
    
    console.log(`\n[EXECUTIVE SUMMARY]`);
    console.log("-".repeat(70));
    console.log(data.narrative || 'No narrative available');
    console.log("-".repeat(70));
    
    console.log(`\n[SAVED TO] ${data.saved_to || 'N/A'}`);
    console.log("="+"=".repeat(69) + "\n");
}

// Display product analysis results
function displayProductAnalysis(data) {
    console.log('[DISPLAY] Raw data received:', data);
    
    // Handle different data formats
    let analysis, summary, meta, dist;
    
    if (data.analysis) {
        // Format from /analyze endpoint
        analysis = data.analysis;
        summary = analysis.summary;
        meta = analysis.meta;
    } else if (data.meta && data.summary) {
        // Format from /results/latest (direct JSON file)
        meta = data.meta;
        summary = data.summary;
        analysis = { meta, summary, quotes: data.quotes || [], items_scored: data.items_scored || [] };
    } else {
        console.error('[DISPLAY] Unknown data format:', data);
        alert('❌ Error: Cannot display data - unknown format');
        return;
    }
    
    dist = summary.overall_sentiment_distribution;
    
    console.log('[DISPLAY] Parsed data:', { meta, summary, dist });
    
    const total = dist.positive + dist.neutral + dist.negative;
    const posPercent = ((dist.positive / total) * 100).toFixed(1);
    const negPercent = ((dist.negative / total) * 100).toFixed(1);
    const neuPercent = ((dist.neutral / total) * 100).toFixed(1);
    
    // Update Overall Sentiment card
    const sentimentSummary = document.querySelector('.sentiment-summary');
    if (sentimentSummary) {
        sentimentSummary.innerHTML = `
            <div class="sentiment-item">
                <div class="sentiment-value positive">${posPercent}%</div>
                <div class="sentiment-label">Positive</div>
                <div class="progress-bar">
                    <div class="progress-fill positive" style="width: ${posPercent}%; background: #4ade80;"></div>
                </div>
            </div>
            <div class="sentiment-item">
                <div class="sentiment-value negative">${negPercent}%</div>
                <div class="sentiment-label">Negative</div>
                <div class="progress-bar">
                    <div class="progress-fill negative" style="width: ${negPercent}%; background: #f87171;"></div>
                </div>
            </div>
            <div class="sentiment-item">
                <div class="sentiment-value neutral">${neuPercent}%</div>
                <div class="sentiment-label">Neutral</div>
                <div class="progress-bar">
                    <div class="progress-fill neutral" style="width: ${neuPercent}%; background: #fbbf24;"></div>
                </div>
            </div>
        `;
    }
    
    // Update Analysis Stats card
    const productName = data.product || meta.product || 'Unknown Product';
    const resultCards = document.querySelectorAll('.result-card');
    if (resultCards[1]) {
        resultCards[1].querySelector('div[style*="font-size"]').innerHTML = `
            <p><strong>Product:</strong> ${productName}</p>
            <p><strong>Total Posts Analyzed:</strong> ${meta.sample_size}</p>
            <p><strong>Time Window:</strong> ${meta.time_window}</p>
            <p><strong>Subreddits:</strong> ${meta.subreddits.join(', ')}</p>
            <p><strong>Avg Sentiment Score:</strong> ${summary.avg_sentiment_score.toFixed(3)}</p>
            <p><strong>Last Updated:</strong> ${new Date().toLocaleString()}</p>
        `;
    }
    
    // Update Top Keywords card
    if (resultCards[2] && summary.top_phrases) {
        const positivePhrases = summary.top_phrases.positive.slice(0, 5).join(', ') || 'N/A';
        const negativePhrases = summary.top_phrases.negative.slice(0, 5).join(', ') || 'N/A';
        const neutralPhrases = summary.top_phrases.neutral.slice(0, 5).join(', ') || 'N/A';
        
        resultCards[2].querySelector('div[style*="font-size"]').innerHTML = `
            <p><strong>Positive:</strong> ${positivePhrases}</p>
            <p><strong>Negative:</strong> ${negativePhrases}</p>
            <p><strong>Neutral:</strong> ${neutralPhrases}</p>
        `;
    }
    
    // Update Top Themes in Performance Metrics card
    if (resultCards[3] && summary.themes && summary.themes.length > 0) {
        const themesHtml = summary.themes.slice(0, 5).map(theme => 
            `<p><strong>${theme.name}:</strong> ${theme.volume} mentions</p>`
        ).join('');
        
        resultCards[3].querySelector('h3').innerHTML = `
            <span class="result-icon">🎯</span>
            Top Themes
        `;
        resultCards[3].querySelector('div[style*="font-size"]').innerHTML = themesHtml;
    }
    
    // Update Sample Posts
    const samplePosts = document.querySelector('.sample-posts');
    if (samplePosts && analysis.quotes && analysis.quotes.length > 0) {
        samplePosts.innerHTML = analysis.quotes.slice(0, 4).map(quote => {
            const sentimentClass = quote.sentiment.toLowerCase();
            const icon = quote.sentiment === 'positive' ? '😊' : 
                        quote.sentiment === 'negative' ? '😞' : '😐';
            
            return `
                <div class="post-item ${sentimentClass}">
                    <div class="post-content">"${quote.excerpt}"</div>
                    <div class="post-meta">
                        <span>${icon} Sentiment: ${quote.sentiment}</span>
                        <span><a href="${quote.permalink}" target="_blank">View on Reddit</a></span>
                    </div>
                </div>
            `;
        }).join('');
    }
    
    // Hide "Detailed Text Analysis" section for product analysis (it's for text analysis only)
    const detailedSection = document.getElementById('detailedAnalysis');
    if (detailedSection) {
        detailedSection.style.display = 'none';
        console.log('[DISPLAY] Hiding detailed text analysis section (showing product results cards instead)');
    }
    
    // Show narrative in console
    const message = `
✅ Analysis Complete!

Product: ${data.product}
Sample Size: ${meta.sample_size} items

Sentiment Distribution:
- Positive: ${dist.positive} (${posPercent}%)
- Neutral: ${dist.neutral} (${neuPercent}%)
- Negative: ${dist.negative} (${negPercent}%)

Average Score: ${summary.avg_sentiment_score.toFixed(3)}

${data.narrative}
    `;
    
    console.log(message);
}

function loadDetailedAnalysis() {
    const analysisData = localStorage.getItem('lastAnalysis');
    
    if (analysisData) {
        const analysis = JSON.parse(analysisData);
        displayDetailedAnalysis(analysis);
    } else {
        // Show a notice if no analysis data is available
        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.get('detailed') === 'true') {
            showNoDataNotice();
        }
    }
}

function showNoDataNotice() {
    const detailedSection = document.getElementById('detailedAnalysis');
    detailedSection.innerHTML = `
        <div class="no-data-notice">
            <div class="notice-card">
                <h3 class="notice-title">
                    <span class="notice-icon">📝</span>
                    No Analysis Data Available
                </h3>
                <p class="notice-description">
                    It looks like no text has been analyzed yet. Go to the home page to analyze some text first!
                </p>
                <div class="notice-actions">
                    <a href="dashboard.html" class="action-btn">
                        🔍 Analyze Text Now
                    </a>
                </div>
            </div>
        </div>
    `;
    detailedSection.style.display = 'block';
}

function displayDetailedAnalysis(analysis) {
    // Show the detailed analysis section
    document.getElementById('detailedAnalysis').style.display = 'block';
    
    // Update timestamp
    const timestamp = new Date(analysis.timestamp);
    document.getElementById('analysisTimestamp').textContent = 
        `Analyzed on ${timestamp.toLocaleDateString()} at ${timestamp.toLocaleTimeString()}`;
    
    // Display analyzed text
    document.getElementById('analyzedTextDisplay').textContent = analysis.text;
    
    // Update text statistics
    document.getElementById('wordCount').textContent = analysis.wordCount;
    document.getElementById('characterCount').textContent = analysis.characterCount;
    document.getElementById('sentenceCount').textContent = analysis.sentences;
    
    // Update detailed metrics
    document.getElementById('positiveDetail').textContent = `${analysis.result.breakdown.positive}%`;
    document.getElementById('neutralDetail').textContent = `${analysis.result.breakdown.neutral}%`;
    document.getElementById('negativeDetail').textContent = `${analysis.result.breakdown.negative}%`;
    document.getElementById('confidenceDetail').textContent = `${analysis.result.confidence}%`;
    
}

function exportDetailedAnalysis() {
    const analysis = localStorage.getItem('lastAnalysis');
    if (!analysis) {
        alert('No analysis data available to export!');
        return;
    }
    
    const data = JSON.parse(analysis);
    const exportData = {
        analyzedText: data.text,
        timestamp: data.timestamp,
        sentiment: data.result.overall,
        confidence: data.result.confidence,
        breakdown: data.result.breakdown,
        textStats: {
            words: data.wordCount,
            characters: data.characterCount,
            sentences: data.sentences
        }
    };
    
    const blob = new Blob([JSON.stringify(exportData, null, 2)], {
        type: 'application/json'
    });
    
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `sentiment-analysis-${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    alert('📊 Detailed analysis exported successfully!');
}

function compareAnalysis() {
    alert('🔄 Comparison feature coming soon! This will allow you to compare multiple analyses.');
}

function exportResults() {
    alert('📊 Exporting general results... (Feature coming soon!)');
}

function refreshAnalysis() {
    alert('🔄 Refreshing analysis... (Feature coming soon!)');
    setTimeout(() => {
        location.reload();
    }, 1000);
}

function viewDetails() {
    // Scroll to detailed analysis if it exists
    const detailedSection = document.getElementById('detailedAnalysis');
    if (detailedSection && detailedSection.style.display !== 'none') {
        detailedSection.scrollIntoView({ behavior: 'smooth' });
    } else {
        alert('💡 Analyze text on the home page first to see detailed results!');
    }
}