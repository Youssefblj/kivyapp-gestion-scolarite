import sqlite3

conn = sqlite3.connect("gestion.db")
c = conn.cursor()

# حذف التكرارات والإبقاء على أول نسخة فقط
c.execute("""
DELETE FROM formateurs
WHERE id NOT IN (
    SELECT MIN(id)
    FROM formateurs
    GROUP BY email
)
""")

conn.commit()
conn.close()

print("✅ تم حذف التكرارات بنجاح!")
