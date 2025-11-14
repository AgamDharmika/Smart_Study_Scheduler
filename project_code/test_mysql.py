"""
MySQL Connection Test Script
This will help diagnose connection issues with your MySQL database.
"""

import mysql.connector
import sys
import os

def test_mysql_connection():
    print("=" * 60)
    print("            MySQL Connection Test")
    print("=" * 60)
    
    # Test different password scenarios
    passwords_to_try = [
        "Balaji@1",      # Your current password
        "",              # Empty password
        "root",          # Common default
        "password",      # Another common default
        "admin",         # Another common default
        "mysql"          # Another common default
    ]
    
    host = "localhost"
    user = "root"
    
    print(f"Testing connection to MySQL:")
    print(f"Host: {host}")
    print(f"User: {user}")
    print("-" * 60)
    
    connection_successful = False
    working_password = None
    
    for password in passwords_to_try:
        print(f"Trying password: {'(empty)' if password == '' else password}")
        
        try:
            connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                auth_plugin='mysql_native_password'  # Try with explicit auth plugin
            )
            
            if connection.is_connected():
                print(f"✅ SUCCESS! Connected with password: {password}")
                
                # Get server info
                cursor = connection.cursor()
                cursor.execute("SELECT VERSION()")
                version = cursor.fetchone()
                print(f"   MySQL Server version: {version[0]}")
                
                # Show databases
                cursor.execute("SHOW DATABASES")
                databases = cursor.fetchall()
                db_list = [db[0] for db in databases]
                print(f"   Available databases: {db_list}")
                
                # Test creating a database
                try:
                    cursor.execute("CREATE DATABASE IF NOT EXISTS smart_scheduler")
                    print("   ✅ Successfully created/verified 'smart_scheduler' database")
                except Exception as e:
                    print(f"   ⚠️  Database creation issue: {e}")
                
                connection.close()
                connection_successful = True
                working_password = password
                break
                
        except mysql.connector.Error as err:
            error_code = err.errno
            if error_code == 1045:
                print(f"   ❌ Access denied - wrong password")
            elif error_code == 2003:
                print(f"   ❌ Can't connect to MySQL server - is it running?")
            else:
                print(f"   ❌ MySQL Error {error_code}: {err}")
        except Exception as e:
            print(f"   ❌ General error: {e}")
    
    print("-" * 60)
    
    if connection_successful:
        print(f"🎉 SOLUTION FOUND!")
        print(f"Your working MySQL password is: {working_password}")
        print(f"\nUpdate your .env file:")
        print(f"MYSQL_PASSWORD={working_password}")
        
        # Update the .env file automatically
        try:
            update_env_file(working_password)
            print(f"✅ .env file updated automatically!")
        except Exception as e:
            print(f"⚠️  Could not auto-update .env file: {e}")
            
    else:
        print("❌ Could not establish connection with any common passwords.")
        print("\n🔧 Troubleshooting steps:")
        print("1. Check if MySQL service is running:")
        print("   Windows: services.msc -> MySQL80 (or similar)")
        print("2. Try resetting your MySQL root password")
        print("3. Check MySQL Workbench connection settings")
        print("4. Try creating a new MySQL user")

def update_env_file(working_password):
    """Update the .env file with the working password"""
    env_path = ".env"
    
    if os.path.exists(env_path):
        with open(env_path, 'r') as file:
            lines = file.readlines()
        
        # Update the password line
        with open(env_path, 'w') as file:
            for line in lines:
                if line.startswith('MYSQL_PASSWORD='):
                    file.write(f'MYSQL_PASSWORD={working_password}\n')
                else:
                    file.write(line)
    else:
        print("⚠️  .env file not found")

def check_mysql_service():
    """Check if MySQL service is running on Windows"""
    print("\n🔍 Checking MySQL service status...")
    
    try:
        import subprocess
        result = subprocess.run(['sc', 'query', 'MySQL80'], capture_output=True, text=True)
        if 'RUNNING' in result.stdout:
            print("✅ MySQL80 service is running")
        else:
            print("❌ MySQL80 service is not running")
            print("Try starting it with: net start mysql80")
    except Exception as e:
        print(f"Could not check service status: {e}")

if __name__ == "__main__":
    check_mysql_service()
    test_mysql_connection()
    
    print("\n" + "=" * 60)
    print("Test completed. If successful, try starting your app again:")
    print("python backend/app.py")
    print("=" * 60)