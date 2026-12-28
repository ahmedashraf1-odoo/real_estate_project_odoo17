import json
import requests

from datetime import date

url = 'http://localhost:8069'
db = 'Real-Estate-db1'
username = 'admin'
password = 'admin'

# Step 1: Authenticate
auth_payload = {
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
        "service": "common",
        "method": "authenticate",
        "args": [db, username, password, {}]
    },
    "id": 1
}

response = requests.post(f'{url}/jsonrpc', json=auth_payload)
uid = response.json()['result']
print('uid:', uid)


# Step 2: Create a maintenance request (tenant mobile app use case)
# create_payload = {
#     "jsonrpc": "2.0",
#     "method": "call",
#     "params": {
#         "service": "object",
#         "method": "execute_kw",
#         "args": [
#             db, uid, password,
#             'maintenance.request',
#             'create',
#             [{
#                 'lease_id': 3,  # Use a valid property ID
#                 'issue_type': 'air_condition',
#                 'description': 'Air conditioning stopped working',
#                 'urgency': 'high'
#             }]
#         ]
#     },
#     "id": 2
# }

# response = requests.post(f'{url}/jsonrpc', json=create_payload)
# result_json = response.json()
# print(result_json)
# if 'error' in result_json:
#     print("Error creating maintenance request:")
#     print(json.dumps(result_json['error'], indent=4))
# else:
#     new_request_id = result_json['result']
#     print(f"Successfully created maintenance request with ID: {new_request_id}")

#**************************************************************************

# Step 2: Create a Payment
today = date.today().isoformat()
create_payload = {
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
        "service": "object",
        "method": "execute_kw",
        "args": [
            db, uid, password,
            'lease.payment',
            'create',
            [{
                'lease_id': 3,
                'due_date':today,
                'amount': 5000.0,
                'payment_date': '2026-12-22',
                'payment_method_id': 1
            }]
        ]
    },
    "id": 2
}

response = requests.post(f'{url}/jsonrpc', json=create_payload)
result_json = response.json()

print(result_json)

if 'error' in result_json:
    print("Error creating payment:")
    print(json.dumps(result_json['error'], indent=4))
else:
    new_payment_id = result_json['result']
    print(f"Successfully created payment with ID: {new_payment_id}")


#***************************************************************************************************


