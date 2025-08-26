import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g, abort

# --- Flask Application ---

app = Flask(__name__)

# --- Database Helper Functions ---

DATABASE = 'database.db'

def get_db():
    """Opens a new database connection if there is none yet for the current application context."""
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        # Use Row objects to allow accessing columns by name
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    """Closes the database connection at the end of the request."""
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# --- Application Routes ---

@app.route('/', methods=['GET'])
def index():
    """
    Renders the main page which includes a form to create new links
    and a list of already created links.
    """
    db = get_db()
    cursor = db.execute('SELECT id, created_at, custom_id, target_url FROM links ORDER BY created_at DESC')
    links = cursor.fetchall()
    return render_template('index.html', links=links)

@app.route('/create', methods=['POST'])
def create_link():
    """
    Handles the creation of a new link.
    """
    custom_id = request.form.get('custom_id')
    target_url = request.form.get('target_url')

    if not custom_id or not target_url:
        # Basic validation
        return "Custom ID and Target URL are required!", 400

    try:
        db = get_db()
        db.execute(
            'INSERT INTO links (custom_id, target_url) VALUES (?, ?)',
            (custom_id, target_url)
        )
        db.commit()
    except sqlite3.IntegrityError:
        # This error occurs if the custom_id is not unique
        return f"Error: Custom ID '{custom_id}' already exists.", 409
    except Exception as e:
        return f"An unexpected error occurred: {e}", 500

    return redirect(url_for('index'))

@app.route('/<custom_id>')
def perform_redirect(custom_id):
    """
    Redirects the user to the target URL and logs the click.
    """
    db = get_db()
    # Find the link in the database
    link = db.execute(
        'SELECT id, target_url FROM links WHERE custom_id = ?', (custom_id,)
    ).fetchone()

    if link is None:
        # If the link doesn't exist, return a 404 Not Found error
        abort(404)

    # Log the click event
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent')
    db.execute(
        'INSERT INTO clicks (link_id, ip_address, user_agent) VALUES (?, ?, ?)',
        (link['id'], ip_address, user_agent)
    )
    db.commit()

    # Redirect to the target URL
    return redirect(link['target_url'])

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
