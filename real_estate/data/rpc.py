import xmlrpc.client

url = 'http://localhost:8017'
db = 'real_estate_db'
username = 'admin'
password = 'admin'

# Step 1: Authenticate
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

# Step 2: Get available properties
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

user = models.execute_kw(
    db, uid, password,
    'res.users', 'search_read',
    [[]],
    {'fields': ['name']}
)
print(user[0]['name'])

tenants = models.execute_kw(
    db, uid, password,
    'real_estate.tenant', 'search_read',
    [[('active', '=', True)]],
    {'fields': ['name']}
)

print(tenants)
