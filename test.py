from database import get_connection

con = get_connection()

if con.is_connected():
    print("Database connected successfully!")

con.close()
print("Program completed!")