import os
import sys

# Correct the path to the api directory
api_dir = os.path.join(os.path.dirname(__file__), 'api')

# Ensure backend_api.py is in the path
sys.path.insert(0, api_dir)

print("="*70)
print("[INIT] STARTING BACKEND API WITH PICKLE FILE")
print("="*70)
print(f"\nProject directory: {os.path.dirname(__file__)}")
print(f"Server will start at: http://localhost:5000\n")

# Import and run the backend
os.chdir(api_dir)
from backend_api import app, initialize_system

if __name__ == '__main__':
    # Initialize system
    initialize_system()
    
    # Run Flask app
    print("="*70)
    print("[LOCATION] Server: http://localhost:5000")
    print(" Docs: http://localhost:5000/")
    print("\n[TIP] Available endpoints:")
    print("   GET  /              - API information")
    print("   GET  /health        - Health check")
    print("   POST /analyze       - Full product analysis (FAST!)")
    print("   POST /quick-analyze - Quick analysis (FAST!)")
    print("   POST /analyze-text  - Analyze text sentiment")
    print("   GET  /categories    - List categories")
    print("   GET  /package-info  - Package information")
    print("\n[FAST] Multi-core processing enabled!")
    print("="*70 + "\n")
    
    app.run(debug=False, host='0.0.0.0', port=5000)