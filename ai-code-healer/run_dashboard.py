import uvicorn
import os
import sys

# Ensure code_heal is on sys.path
sys.path.insert(0, os.path.dirname(__file__))

if __name__ == "__main__":
    from web.server import app
    print("Launching AI Code Healer Dashboard...")
    print("Dashboard available at: http://localhost:8080")
    uvicorn.run(app, host="0.0.0.0", port=8080, reload=False)
