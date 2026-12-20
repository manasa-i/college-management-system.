import mysql.connector

def get_connection():

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="kmanasa123",
        database="college_management"
    )

    return connection