// Dashboard specific JavaScript functions

// Product search from dashboard
async function analyzeProductDashboard() {
    const productInput = document.getElementById('productInput');
    const productName = productInput.value.trim();
    
    if (!productName) {
        alert('Please enter a product name! 📝');
        return;
    }
    
    if (productName.length < 3) {
        alert('Please enter at least 3 characters! ✍️');
        return;
    }
    
    // Show confirmation
    const confirmed = confirm(`🔍 Analyze "${productName}" from Reddit?\n\nThis will:\n- Collect Reddit discussions\n- Analyze sentiment\n- Take 30-60 seconds\n\nContinue?`);
    
    if (!confirmed) {
        return;
    }
    
    // Redirect to results page with product parameter
    window.location.href = `results.html?product=${encodeURIComponent(productName)}`;
}

function startAnalysis() {
    const productName = prompt('Enter product name to analyze:');
    if (productName) {
        window.location.href = `results.html?product=${encodeURIComponent(productName)}`;
    }
}

function exportData() {
    alert('Preparing data export... 📥\n(Feature will connect to your analysis results)');
}

function viewLogs() {
    alert('Loading system logs... 📋\n(Will show processing history and status)');
}

async function refreshData() {
    try {
        // Reload dashboard data
        await loadDashboardData();
        alert('✅ Dashboard data refreshed successfully!');
    } catch (error) {
        alert('❌ Cannot connect to backend. Make sure the server is running.');
    }
}

// Load dashboard data from backend
async function loadDashboardData() {
    try {
        // Fetch health status
        const healthResponse = await fetch(`${window.API_BASE_URL}/health`);
        const healthData = await healthResponse.json();
        
        // Update backend status card
        const backendStatus = document.getElementById('backendStatus');
        const backendInfo = document.getElementById('backendInfo');
        const statusChange = document.getElementById('statusChange');
        const systemStatus = document.getElementById('systemStatus');
        const systemInfo = document.getElementById('systemInfo');
        
        if (healthData.status === 'healthy') {
            if (backendStatus) backendStatus.textContent = '✅ Online';
            if (backendInfo) backendInfo.textContent = 'Backend connected';
            if (statusChange) {
                statusChange.textContent = '✅ Healthy';
                statusChange.className = 'card-change positive-change';
            }
            if (systemStatus) {
                systemStatus.textContent = 'Online';
                systemStatus.style.color = '#4ade80';
            }
            if (systemInfo) systemInfo.textContent = 'System Healthy';
        } else {
            if (backendStatus) backendStatus.textContent = '⚠️ Warning';
            if (backendInfo) backendInfo.textContent = 'Check backend';
            if (statusChange) {
                statusChange.textContent = '⚠️ Issues detected';
                statusChange.className = 'card-change negative-change';
            }
        }
        
        // Fetch package info
        const packageResponse = await fetch(`${window.API_BASE_URL}/package-info`);
        const packageData = await packageResponse.json();
        
        // Update package version card
        const packageVersion = document.getElementById('packageVersion');
        const versionInfo = document.getElementById('versionInfo');
        
        if (packageVersion) packageVersion.textContent = `v${packageData.version}`;
        if (versionInfo) {
            versionInfo.textContent = packageData.description || 'Sentiment Analyzer';
            versionInfo.className = 'card-change positive-change';
        }
        
        // Update categories card
        const categoriesCount = document.getElementById('categoriesCount');
        const categoriesInfo = document.getElementById('categoriesInfo');
        const categoriesChange = document.getElementById('categoriesChange');
        
        if (categoriesCount) categoriesCount.textContent = packageData.categories.length;
        if (categoriesInfo) categoriesInfo.textContent = 'product categories';
        if (categoriesChange) {
            categoriesChange.textContent = `✅ ${packageData.categories.join(', ')}`;
            categoriesChange.className = 'card-change positive-change';
        }
        
        // Update posts analyzed (from localStorage or default)
        const lastAnalysis = localStorage.getItem('lastAnalysis');
        const productAnalysis = localStorage.getItem('productAnalysis');
        
        const totalPosts = document.getElementById('totalPosts');
        const postsChange = document.getElementById('postsChange');
        
        if (productAnalysis) {
            const data = JSON.parse(productAnalysis);
            if (totalPosts) totalPosts.textContent = data.analysis.meta.sample_size;
            if (postsChange) {
                postsChange.textContent = `✅ Last: ${data.product}`;
                postsChange.className = 'card-change positive-change';
            }
            
            // Update sentiment card
            const positiveSentiment = document.getElementById('positiveSentiment');
            const sentimentChange = document.getElementById('sentimentChange');
            const dist = data.analysis.summary.overall_sentiment_distribution;
            const total = dist.positive + dist.neutral + dist.negative;
            const posPercent = ((dist.positive / total) * 100).toFixed(0);
            
            if (positiveSentiment) positiveSentiment.textContent = `${posPercent}%`;
            if (sentimentChange) {
                sentimentChange.textContent = `${dist.positive} positive posts`;
                sentimentChange.className = 'card-change positive-change';
            }
        } else {
            if (totalPosts) totalPosts.textContent = '0';
            if (postsChange) postsChange.textContent = 'No analysis yet';
            
            const positiveSentiment = document.getElementById('positiveSentiment');
            const sentimentChange = document.getElementById('sentimentChange');
            if (positiveSentiment) positiveSentiment.textContent = '--';
            if (sentimentChange) sentimentChange.textContent = 'Analyze a product first';
        }
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        
        // Show offline status
        const backendStatus = document.getElementById('backendStatus');
        const backendInfo = document.getElementById('backendInfo');
        const statusChange = document.getElementById('statusChange');
        const systemStatus = document.getElementById('systemStatus');
        const systemInfo = document.getElementById('systemInfo');
        
        if (backendStatus) backendStatus.textContent = '❌ Offline';
        if (backendInfo) backendInfo.textContent = 'Cannot connect';
        if (statusChange) {
            statusChange.textContent = '❌ Start backend server';
            statusChange.className = 'card-change negative-change';
        }
        if (systemStatus) {
            systemStatus.textContent = 'Offline';
            systemStatus.style.color = '#f87171';
        }
        if (systemInfo) systemInfo.textContent = 'Backend not running';
    }
}

// Animate progress ring on page load
document.addEventListener('DOMContentLoaded', function() {
    // Load dashboard data from backend
    loadDashboardData();
    
    setTimeout(() => {
        const progressRing = document.querySelector('.progress-ring-progress');
        if (progressRing) {
            // 98% uptime = 98% of circle (314 total, so 6.28 remaining)
            progressRing.style.strokeDashoffset = '6.28';
        }
    }, 1000);

    // Product input - Enter key support
    const productInput = document.getElementById('productInput');
    if (productInput) {
        productInput.addEventListener('keypress', function(event) {
            if (event.key === 'Enter') {
                event.preventDefault();
                analyzeProductDashboard();
            }
        });
    }

    // Character counter for textarea
    const textarea = document.getElementById('sentimentInput');
    const charCount = document.getElementById('charCount');
    
    if (textarea && charCount) {
        textarea.addEventListener('input', function() {
            const count = this.value.length;
            charCount.textContent = count;
            
            // Change color based on character limit
            if (count > 900) {
                charCount.style.color = '#f87171';
            } else if (count > 700) {
                charCount.style.color = '#fbbf24';
            } else {
                charCount.style.color = 'rgba(255, 255, 255, 0.7)';
            }
        });
    }
});

// Main sentiment analysis function - NOW USES REAL API
async function analyzeSentiment() {
    const input = document.getElementById('sentimentInput').value.trim();
    
    if (!input) {
        alert('Please enter some text to analyze! 📝');
        return;
    }
    
    if (input.length < 5) {
        alert('Please enter at least 5 characters for meaningful analysis! ✍️');
        return;
    }
    
    // Show loading state
    const analyzeBtn = document.querySelector('.analyze-btn');
    const originalText = analyzeBtn.innerHTML;
    analyzeBtn.innerHTML = '<span class="btn-icon">⏳</span>Analyzing...';
    analyzeBtn.disabled = true;
    
    try {
        // Call real backend API - Using /analyze endpoint (same as CLI)
        const response = await fetch(`${window.API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                product_name: input,
                max_items: 50,
                time_window: 7,
                subreddits: ['all'],
                min_score: 1
            })
        });
        
        if (!response.ok) {
            throw new Error('API request failed');
        }
        
        const data = await response.json();
        
        // Convert API response to display format
        const result = convertApiResponse(data);
        displayResult(result);
        
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Failed to connect to backend API. Make sure the server is running at http://localhost:5000');
        
        // Fallback to mock analysis
        const result = mockSentimentAnalysis(input);
        displayResult(result);
    } finally {
        // Reset button
        analyzeBtn.innerHTML = originalText;
        analyzeBtn.disabled = false;
    }
}

// Convert /analyze API response to frontend format
function convertApiResponse(apiData) {
    // /analyze endpoint returns product analysis data
    if (!apiData.success || !apiData.analysis) {
        // Fallback if no data
        return {
            overall: 'Neutral',
            confidence: 50,
            icon: '😐',
            breakdown: { positive: 33, neutral: 34, negative: 33 }
        };
    }
    
    const summary = apiData.analysis.summary;
    const dist = summary.overall_sentiment_distribution;
    const total = dist.positive + dist.neutral + dist.negative;
    
    // Calculate percentages
    const positive = Math.round((dist.positive / total) * 100);
    const neutral = Math.round((dist.neutral / total) * 100);
    const negative = Math.round((dist.negative / total) * 100);
    
    // Determine overall sentiment
    let overall = 'Neutral';
    let icon = '😐';
    
    if (positive > neutral && positive > negative) {
        overall = 'Positive';
        icon = '😊';
    } else if (negative > positive && negative > neutral) {
        overall = 'Negative';
        icon = '😞';
    }
    
    // Calculate confidence based on sample size and distribution
    const sampleSize = apiData.analysis.meta.sample_size;
    const dominance = Math.max(positive, neutral, negative);
    const confidence = Math.min(95, Math.round((dominance + Math.min(sampleSize, 30)) / 1.3));
    
    return {
        overall: overall,
        confidence: confidence,
        icon: icon,
        breakdown: {
            positive: positive,
            neutral: neutral,
            negative: negative
        }
    };
}

// Mock sentiment analysis (replace with actual API call later)
function mockSentimentAnalysis(text) {
    const positiveWords = ['good', 'great', 'excellent', 'amazing', 'awesome', 'love', 'like', 'happy', 'wonderful', 'fantastic', 'perfect', 'brilliant', 'outstanding', 'superb', 'magnificent'];
    const negativeWords = ['bad', 'terrible', 'awful', 'hate', 'horrible', 'disgusting', 'worst', 'pathetic', 'useless', 'disappointing', 'frustrating', 'annoying', 'stupid', 'ridiculous'];
    
    const words = text.toLowerCase().split(/\W+/);
    let positiveCount = 0;
    let negativeCount = 0;
    
    words.forEach(word => {
        if (positiveWords.includes(word)) positiveCount++;
        if (negativeWords.includes(word)) negativeCount++;
    });
    
    // Calculate percentages
    const total = Math.max(positiveCount + negativeCount, 1);
    let positive = Math.round((positiveCount / total) * 100);
    let negative = Math.round((negativeCount / total) * 100);
    
    // If no sentiment words found, classify as neutral
    if (positiveCount === 0 && negativeCount === 0) {
        positive = 20;
        negative = 15;
    }
    
    const neutral = Math.max(0, 100 - positive - negative);
    
    // Determine overall sentiment
    let overallSentiment = 'Neutral';
    let confidence = 75;
    let icon = '😐';
    
    if (positive > negative && positive > neutral) {
        overallSentiment = 'Positive';
        icon = '😊';
        confidence = Math.min(95, 70 + positive);
    } else if (negative > positive && negative > neutral) {
        overallSentiment = 'Negative';
        icon = '😞';
        confidence = Math.min(95, 70 + negative);
    } else {
        confidence = Math.min(85, 60 + neutral);
    }
    
    return {
        overall: overallSentiment,
        confidence: confidence,
        icon: icon,
        breakdown: {
            positive: positive,
            neutral: neutral,
            negative: negative
        }
    };
}

// Display analysis results
function displayResult(result) {
    const resultContainer = document.getElementById('resultContainer');
    const analyzedText = document.getElementById('sentimentInput').value;
    
    // Store analysis data for detailed results page
    const detailedAnalysis = {
        text: analyzedText,
        timestamp: new Date().toISOString(),
        result: result,
        wordCount: analyzedText.split(/\s+/).length,
        characterCount: analyzedText.length,
        sentences: analyzedText.split(/[.!?]+/).filter(s => s.trim().length > 0).length
    };
    
    localStorage.setItem('lastAnalysis', JSON.stringify(detailedAnalysis));
    
    // Update result content
    document.getElementById('resultIcon').textContent = result.icon;
    document.getElementById('sentimentLabel').textContent = result.overall;
    document.getElementById('confidenceBadge').textContent = `${result.confidence}% Confidence`;
    
    // Update sentiment label color
    const sentimentLabel = document.getElementById('sentimentLabel');
    sentimentLabel.className = 'score-value';
    if (result.overall === 'Positive') {
        sentimentLabel.style.color = '#4ade80';
    } else if (result.overall === 'Negative') {
        sentimentLabel.style.color = '#f87171';
    } else {
        sentimentLabel.style.color = '#fbbf24';
    }
    
    // Update breakdown bars with animation
    setTimeout(() => {
        document.getElementById('positiveBar').style.width = `${result.breakdown.positive}%`;
        document.getElementById('neutralBar').style.width = `${result.breakdown.neutral}%`;
        document.getElementById('negativeBar').style.width = `${result.breakdown.negative}%`;
        
        document.getElementById('positivePercent').textContent = `${result.breakdown.positive}%`;
        document.getElementById('neutralPercent').textContent = `${result.breakdown.neutral}%`;
        document.getElementById('negativePercent').textContent = `${result.breakdown.negative}%`;
    }, 100);
    
    // Show result container with animation
    resultContainer.style.display = 'block';
    setTimeout(() => {
        resultContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 300);
}

// Analyze another text function
function analyzeAnother() {
    document.getElementById('sentimentInput').value = '';
    document.getElementById('charCount').textContent = '0';
    document.getElementById('resultContainer').style.display = 'none';
    document.getElementById('sentimentInput').focus();
}