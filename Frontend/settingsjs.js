// Settings page specific JavaScript

// Range input handlers
document.addEventListener('DOMContentLoaded', function() {
    const confidenceRange = document.getElementById('confidenceRange');
    const resultsRange = document.getElementById('resultsRange');
    const retentionRange = document.getElementById('retentionRange');

    if (confidenceRange) {
        confidenceRange.oninput = function() {
            document.getElementById('confidenceValue').textContent = this.value + '%';
        };
    }

    if (resultsRange) {
        resultsRange.oninput = function() {
            document.getElementById('resultsValue').textContent = this.value;
        };
    }

    if (retentionRange) {
        retentionRange.oninput = function() {
            document.getElementById('retentionValue').textContent = this.value + ' days';
        };
    }
});

// Settings functions
function saveSettings() {
    alert('Settings saved successfully! 💾');
}

function resetSettings() {
    if (confirm('Are you sure you want to reset all settings to defaults?')) {
        alert('Settings reset to defaults! 🔄');
        location.reload();
    }
}

function testConnection() {
    alert('Testing connection... ✓ All connections successful! 🔍');
}

