import sqlite3  # Import SQLite library to work with database

# Connect to the SQLite database file 
conn = sqlite3.connect("database/database.db")

# Create a cursor object to execute SQL queries
cur = conn.cursor()

# Print all tables present in the database
print("All Tables in Database:")
cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
print(cur.fetchall())  # Fetch and print all table names

#  USERS TABLE 
print("\n=== USERS TABLE ====")

# Fetch all records from 'users' table
cur.execute("SELECT * FROM users")
users = cur.fetchall()

# Check if users exist
if users:
    for user in users:
        print(f"ID: {user[0]}")          # User ID
        print(f"Username: {user[1]}")    # Username
        print(f"Password: {user[2]}")    # Password
        print("-----------------------------")
else:
    print("No users found")  # If table is empty

#  CHATS TABLE STRUCTURE 
# Get column info of 'chats' table
cur.execute("PRAGMA table_info(chats)")

# Extract column names
columns = [col[1] for col in cur.fetchall()]

# Check if 'created_at' column exists
has_date = "created_at" in columns

#  CHATS TABLE DATA 
print("\n=== CHATS TABLE ====")

# Fetch all chat records
cur.execute("SELECT * FROM chats")
chats = cur.fetchall()

# Check if chats exist
if chats:
    for chat in chats:
        print(f"ID: {chat[0]}")          # Chat ID
        print(f"User: {chat[1]}")        # Username or user ID
        print(f"Message: {chat[2]}")     # User message
        print(f"Reply: {chat[3]}")       # Bot reply

        # Print date only if column exists
        if has_date:
            print(f"Date: {chat[4]}")

        print("-----------------------------")
else:
    print("No chat history found")  # If no chats

# Close database connection
conn.close()

print("\nDatabase connection closed.")  # Confirmation message
