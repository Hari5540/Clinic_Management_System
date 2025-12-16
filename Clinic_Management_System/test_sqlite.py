# test_sqlite.py
import sqlite3
import tempfile
from pathlib import Path

print("=" * 60)
print("SQLite Diagnostic Test")
print("=" * 60)

# Test 1: Direct SQLite in TEMP
temp_path = Path(tempfile.gettempdir()) / "test_direct.db"
print(f"\n1️⃣ Testing direct SQLite in TEMP: {temp_path}")
try:
    conn = sqlite3.connect(str(temp_path))
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS test (id INTEGER)")
    conn.commit()
    conn.close()
    print("   ✅ SUCCESS - Direct SQLite works!")
    temp_path.unlink()  # Clean up
except Exception as e:
    print(f"   ❌ FAILED: {e}")

# Test 2: SQLite in current directory
local_path = Path.cwd() / "test_local.db"
print(f"\n2️⃣ Testing SQLite in project folder: {local_path}")
try:
    conn = sqlite3.connect(str(local_path))
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS test (id INTEGER)")
    conn.commit()
    conn.close()
    print("   ✅ SUCCESS - Local SQLite works!")
    local_path.unlink()  # Clean up
except Exception as e:
    print(f"   ❌ FAILED: {e}")

# Test 3: Check SQLAlchemy URI format
print(f"\n3️⃣ Testing SQLAlchemy URI format:")
temp_db = Path(tempfile.gettempdir()) / "sqlalchemy_test.db"
# Windows requires 4 slashes for absolute paths
uri_format1 = f"sqlite:///{temp_db}"
uri_format2 = f"sqlite:///{str(temp_db).replace(chr(92), '/')}"  # Forward slashes
print(f"   Format 1: {uri_format1}")
print(f"   Format 2: {uri_format2}")

try:
    from sqlalchemy import create_engine, text
    engine = create_engine(uri_format2)
    with engine.connect() as conn:
        conn.execute(text("CREATE TABLE IF NOT EXISTS test (id INTEGER)"))
        conn.commit()
    print("   ✅ SUCCESS - SQLAlchemy works with forward slashes!")
    temp_db.unlink()
except Exception as e:
    print(f"   ❌ FAILED: {e}")

print("\n" + "=" * 60)