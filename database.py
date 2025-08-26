import sqlite3

# --- Database Initialization Script ---
# This script reads the schema.sql file and executes it
# to create the necessary tables for the application.

# Connect to the database file (it will be created if it doesn't exist)
connection = sqlite3.connect('database.db')

# Open the schema file
with open('schema.sql') as f:
    # Execute the SQL script to create the tables
    connection.executescript(f.read())

# Close the connection to the database
connection.close()

print("Database 'database.db' has been initialized successfully.")
