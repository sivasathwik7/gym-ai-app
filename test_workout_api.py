import urllib.request
import json

# 1. Login
req = urllib.request.Request(
    'http://127.0.0.1:8000/api/auth/login', 
    data=json.dumps({'email': 'demo@fitai.com', 'password': 'password123'}).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
res = urllib.request.urlopen(req)
token = json.loads(res.read().decode())['access_token']

# 2. Log Heavy Bench Press Workout
workout_data = {
    'name': 'Bench Press Heavy Session',
    'notes': 'Testing PR tracker',
    'exercises': [
        {
            'exercise_id': 1,
            'order_index': 1,
            'sets': [
                {'set_number': 1, 'weight_kg': 100.0, 'reps': 5, 'is_completed': True},
                {'set_number': 2, 'weight_kg': 105.0, 'reps': 3, 'is_completed': True}
            ]
        }
    ]
}

req_w = urllib.request.Request(
    'http://127.0.0.1:8000/api/workouts',
    data=json.dumps(workout_data).encode('utf-8'),
    headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {token}'}
)
res_w = urllib.request.urlopen(req_w)
w_out = json.loads(res_w.read().decode())
print(f"Logged Workout ID: {w_out['id']}, Exercises: {len(w_out['exercises'])}")

# 3. Check PRs
req_pr = urllib.request.Request(
    'http://127.0.0.1:8000/api/workouts/prs',
    headers={'Authorization': f'Bearer {token}'}
)
res_pr = urllib.request.urlopen(req_pr)
prs = json.loads(res_pr.read().decode())
print(f"Generated PRs count: {len(prs)}")
for pr in prs:
    print(f" - PR Category: {pr['category']} | Value: {pr['value']}")
