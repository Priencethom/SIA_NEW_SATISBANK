"""Run once (and safely rerun) after importing satisbank_new.sql. Back up first."""
from app import get_db_connection
from werkzeug.security import generate_password_hash

def migrate():
    conn=get_db_connection()
    if conn is None: raise SystemExit('MySQL unavailable; no migration performed.')
    cursor=conn.cursor(dictionary=True)
    try:
        cursor.execute('SHOW COLUMNS FROM users')
        columns={row['Field'] for row in cursor.fetchall()}
        additions={
            'email':'VARCHAR(254) NULL', 'full_name':'VARCHAR(100) NULL',
            'terms_accepted_at':'DATETIME NULL', 'onboarding_completed':'BOOLEAN NOT NULL DEFAULT 0',
            'session_version':'INT NOT NULL DEFAULT 0', 'is_demo':'BOOLEAN NOT NULL DEFAULT 0',
            'updated_at':'TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'}
        for name,definition in additions.items():
            if name not in columns: cursor.execute(f'ALTER TABLE users ADD COLUMN {name} {definition}')
        cursor.execute('SHOW INDEX FROM users')
        if not any(row['Key_name']=='auth_email_unique' for row in cursor.fetchall()):
            cursor.execute('ALTER TABLE users ADD UNIQUE KEY auth_email_unique (email)')
        cursor.execute("""CREATE TABLE IF NOT EXISTS user_preferences (
            user_id INT(11) NOT NULL PRIMARY KEY,
            responses LONGTEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
        cursor.execute('SELECT id,username,password FROM users')
        for user in cursor.fetchall():
            if not user['password'].startswith(('scrypt:','pbkdf2:')):
                cursor.execute('UPDATE users SET password=%s WHERE id=%s',(generate_password_hash(user['password']),user['id']))
        cursor.execute('UPDATE users SET full_name=username WHERE full_name IS NULL')
        conn.commit()
        print('Auth schema ready. Existing passwords hashed; records preserved. Assign real verified emails separately.')
    finally:
        cursor.close();conn.close()
if __name__=='__main__': migrate()
