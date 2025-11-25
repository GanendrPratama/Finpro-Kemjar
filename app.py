from flask import Flask, request, abort
import os

app = Flask(__name__)

# CSS to make the site look "Normal" and corporate
STYLES = """
<style>
    body { font-family: 'Segoe UI', sans-serif; background: #f3f4f6; margin: 0; padding: 0; }
    .nav { background: #1e293b; color: white; padding: 1rem 2rem; display: flex; justify-content: space-between; }
    .container { max-width: 800px; margin: 2rem auto; background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    h1 { color: #1e293b; }
    .btn { background: #2563eb; color: white; text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; }
    input { padding: 0.5rem; border: 1px solid #ccc; border-radius: 4px; width: 60%; }
    .alert { background: #fee2e2; color: #991b1b; padding: 1rem; border-radius: 4px; margin-top: 1rem; border: 1px solid #f87171; }
    pre { background: #1e1e1e; color: #00ff00; padding: 1rem; overflow-x: auto; border-radius: 4px; }
    .footer { text-align: center; margin-top: 2rem; color: #64748b; font-size: 0.8rem; }
</style>
"""

NAVBAR = """
<div class="nav">
    <strong>CorpNet Intranet</strong>
    <div>
        <a href="/" style="color:white; margin-right:15px;">Home</a>
        <a href="/view?page=about.txt" style="color:white;">About</a>
    </div>
</div>
"""

@app.route('/')
def home():
    return f"""
    <html>
    <head><title>CorpNet Home</title>{STYLES}</head>
    <body>
        {NAVBAR}
        <div class="container">
            <h1>Employee Portal</h1>
            <p>Welcome to the internal employee hub. Access docs and search the directory.</p>
            
            <hr style="border-color: #e2e8f0; margin: 20px 0;">
            
            <h3>Search Directory</h3>
            <form action="/search" method="GET">
                <input type="text" name="q" placeholder="Search employee name...">
                <button type="submit" class="btn">Search</button>
            </form>

            <br>
            <h3>Quick Links</h3>
            <ul>
                <li><a href="/view?page=about.txt">Company History</a></li>
                <li><a href="/view?page=contact.txt">Contact IT Support</a></li>
            </ul>
        </div>
        <div class="footer">Internal System v2.1 | Authorized Personnel Only</div>
    </body>
    </html>
    """

# --- VULNERABILITY 1: REFLECTED XSS ---
@app.route('/search')
def search():
    # REAL VULNERABILITY: 
    # We are taking the 'q' parameter and inserting it directly into the HTML string.
    # Flask does not auto-escape strings returned this way.
    # Attack: /search?q=<script>alert(1)</script>
    query = request.args.get('q', '')
    
    return f"""
    <html>
    <head><title>Search Results</title>{STYLES}</head>
    <body>
        {NAVBAR}
        <div class="container">
            <h1>Search Results</h1>
            <p>You searched for: <strong>{query}</strong></p>
            <div class="alert">
                No employees found matching that criteria.
            </div>
            <br>
            <a href="/" class="btn">Back to Home</a>
        </div>
    </body>
    </html>
    """

# --- VULNERABILITY 2: LOCAL FILE INCLUSION (LFI) ---
@app.route('/view')
def view_doc():
    # REAL VULNERABILITY:
    # Taking 'page' parameter and passing it directly to open().
    # No sanitization of "../" allows directory traversal.
    # Attack: /view?page=../../../../etc/passwd (Linux) or /view?page=../../../../windows/win.ini (Windows)
    # Attack: /view?page=app.py (View Source Code)
    
    filename = request.args.get('page', 'about.txt')
    
    content = ""
    try:
        # Create dummy files if they don't exist so the site works normally at first
        if filename in ['about.txt', 'contact.txt'] and not os.path.exists(filename):
            with open(filename, 'w') as f:
                if filename == 'about.txt': f.write("CorpNet was founded in 2024 to provide vulnerable apps.")
                if filename == 'contact.txt': f.write("IT Support: support@corpnet.local\nPhone: 555-0199")

        # THE VULNERABLE LINE
        with open(filename, 'r') as f:
            content = f.read()
            
    except FileNotFoundError:
        content = f"Error: File '{filename}' not found."
    except Exception as e:
        content = f"System Error: {str(e)}"

    return f"""
    <html>
    <head><title>Document Viewer</title>{STYLES}</head>
    <body>
        {NAVBAR}
        <div class="container">
            <h1>Document Viewer</h1>
            <div style="background: #e2e8f0; padding: 10px; border-radius: 4px; margin-bottom: 10px;">
                Reading file: <code>{filename}</code>
            </div>
            <pre>{content}</pre>
            <br>
            <a href="/" class="btn">Back to Home</a>
        </div>
    </body>
    </html>
    """

if __name__ == '__main__':
    # Run on all interfaces so you can test from other devices if needed
    # debug=True gives you the interactive debugger (do not use in production!)
    print("Server running! Access at http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)