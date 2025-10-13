# 🚀 Quick Start Guide

## ✅ Everything is Connected - Here's How to Test

### **Step 1: Start Backend**
```bash
cd c:\Users\aksha\Sentiment_Analysis_on_social_media_data
python start_backend.py
```

**You should see:**
```
[SUCCESS] initialized analyzer (single-core mode for compatibility)
[SERVER] Backend API ready!
* Running on http://127.0.0.1:5000
```

---

### **Step 2: Test with CLI (Verify Backend Works)**
```bash
python product_search_cli.py
```

**Enter:** `iPhone 15`

**You should see:**
```
======================================================================
[SEARCH] Searching for product: iPhone 15
======================================================================
[INFO] This may take 30-60 seconds...
[SUCCESS] ANALYSIS COMPLETE
[PRODUCT] iPhone 15
[SAMPLE SIZE] 98 items analyzed
...
```

✅ **If this works, backend is 100% working!**

---

### **Step 3: Test Frontend Connection**

#### **Option A: Test Connection Page**
```bash
start Frontend\test_connection.html
```

- Click "Test GET /health"
- Should show ✅ Success with JSON response
- Click "Test POST /analyze-text" (will use /analyze)
- Should show sentiment analysis result

#### **Option B: Dashboard**
```bash
start Frontend\dashboard.html
```

**Product Search:**
1. Enter product name: `iPhone 15`
2. Click "Search Product"
3. Confirm dialog
4. Wait 30-60 seconds
5. Results page should load with real data

**Text Analysis:**
1. Enter text: `I love this product!`
2. Click "Analyze Sentiment"
3. See results (uses /analyze endpoint)

---

### **Step 4: Check Results Page**

#### **Direct URL Test:**
```
file:///c:/Users/aksha/Sentiment_Analysis_on_social_media_data/Frontend/results.html?product=iPhone%2015
```

1. Open this URL in browser
2. Click OK on alert
3. Wait 30-60 seconds
4. Page should update with real data
5. Open Console (F12) to see CLI-format output

#### **From Dashboard:**
1. Dashboard → Enter "iPhone 15" → Search
2. Redirects to results page
3. Should show real data

---

## 🔍 Troubleshooting

### **Issue: Results page shows 45%, 25%, 30% (mock data)**

**Cause:** JavaScript not updating the HTML

**Solutions:**

1. **Check Console (F12):**
   - Look for `[RESULTS] Page loaded`
   - Look for `[RESULTS] Product parameter: iPhone 15`
   - Look for `[RESULTS] Starting product analysis...`
   - Look for CLI-format output

2. **Check if API is being called:**
   - Network tab in DevTools
   - Should see POST request to `http://localhost:5000/analyze`

3. **Force reload:**
   - Click "🔍 Test Product Analysis" button
   - Enter product name
   - Should trigger analysis

4. **Check localStorage:**
   - Click "📊 Show Stored Data" button
   - Should load any previously analyzed data

---

### **Issue: Cannot connect to backend**

**Check:**
1. Is `python start_backend.py` running?
2. Is it on port 5000?
3. Check `http://localhost:5000/health` in browser
4. Should return JSON: `{"status": "healthy", ...}`

---

### **Issue: No data found**

**Try:**
1. Shorter product name: `iPhone 15` not `Apple iPhone 15 Pro Max...`
2. Popular products with Reddit discussions
3. Check CLI works first
4. Increase `max_items` in code

---

## 📊 Expected Flow

### **Dashboard → Results (Product Search)**
```
1. User enters "iPhone 15"
2. Dashboard validates input
3. Redirects to: results.html?product=iPhone%2015
4. Results page loads
5. JavaScript reads URL parameter
6. Calls analyzeProduct("iPhone 15")
7. Fetches POST /analyze
8. Waits 30-60 seconds
9. Receives response
10. Calls displayProductAnalysis(data)
11. Updates HTML with real data
12. Shows in console (CLI format)
```

### **What You Should See:**

**Console:**
```
[RESULTS] Page loaded
[RESULTS] Product parameter: iPhone 15
[RESULTS] Starting product analysis...
======================================================================
[SEARCH] Searching for product: iPhone 15
======================================================================
[SUCCESS] ANALYSIS COMPLETE
[PRODUCT] iPhone 15
[SAMPLE SIZE] 98 items analyzed
[SENTIMENT DISTRIBUTION]
   Positive: 45 (45.9%)
   Neutral: 30 (30.6%)
   Negative: 23 (23.5%)
...
```

**Page:**
- Overall Sentiment card updates to real percentages
- Analysis Stats shows product name, sample size
- Top Keywords shows real phrases
- Sample Posts shows real Reddit quotes

---

## ✅ Verification Checklist

- [ ] Backend starts without errors
- [ ] CLI tool works (test with iPhone 15)
- [ ] test_connection.html shows ✅ for /health
- [ ] Dashboard loads and shows backend status
- [ ] Product search redirects to results page
- [ ] Results page shows loading alert
- [ ] Console shows CLI-format output
- [ ] Page updates with real data (not 45%, 25%, 30%)
- [ ] Sample posts show real Reddit quotes

---

## 🎯 Files to Check

1. **`config.js`** - Defines `window.API_BASE_URL`
2. **`api.js`** - API helper functions
3. **`dashboardjs.js`** - Product search & text analysis
4. **`resultsjs.js`** - Product analysis display
5. **`dashboard.html`** - Includes all scripts
6. **`results.html`** - Includes all scripts

**Script load order:**
```html
<script src="config.js"></script>     <!-- 1. Config first -->
<script src="api.js"></script>        <!-- 2. API helpers -->
<script src="homejs.js"></script>     <!-- 3. Navigation -->
<script src="resultsjs.js"></script>  <!-- 4. Page logic -->
```

---

## 💡 Quick Debug Commands

**Check if backend is running:**
```bash
curl http://localhost:5000/health
```

**Check if analyze endpoint works:**
```bash
curl -X POST http://localhost:5000/analyze -H "Content-Type: application/json" -d "{\"product_name\":\"iPhone 15\",\"max_items\":50,\"time_window\":7,\"subreddits\":[\"all\"],\"min_score\":1}"
```

**Check browser console:**
```javascript
// In browser console (F12)
window.API_BASE_URL  // Should show: http://localhost:5000
analyzeProduct('iPhone 15')  // Should trigger analysis
```

---

**If CLI works but frontend doesn't, the issue is in JavaScript, not the backend!**

Check console for errors and verify script loading order.
