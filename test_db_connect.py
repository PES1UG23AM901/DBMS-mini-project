import mysql.connector
from mysql.connector import errors

password = "Virajis1$Great"
user = 'root'
port = 3306

configs = []
hosts = ['localhost', '127.0.0.1', '::1']
auth_plugins = [None, 'mysql_native_password', 'caching_sha2_password']
# try with and without password
for host in hosts:
    for auth in auth_plugins:
        configs.append({'host': host, 'port': port, 'user': user, 'password': password, 'auth_plugin': auth})
configs.append({'host':'localhost','port':port,'user':user,'password':''})

print('Trying {} connection variants...'.format(len(configs)))
for i,c in enumerate(configs,1):
    # remove None entries
    cfg = {k:v for k,v in c.items() if v is not None}
    print('-'*60)
    print(f'Attempt {i}:', cfg)
    try:
        conn = mysql.connector.connect(**cfg)
        print('  -> CONNECTED using', cfg)
        try:
            conn.close()
        except Exception:
            pass
    except errors.ProgrammingError as e:
        print('  -> ProgrammingError:', e)
    except errors.InterfaceError as e:
        print('  -> InterfaceError:', e)
    except errors.DatabaseError as e:
        # includes access denied
        print('  -> DatabaseError:', e)
    except Exception as e:
        print('  -> Other error:', repr(e))

print('Done.')
