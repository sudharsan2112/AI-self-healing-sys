import json
# Broken API Service - Demonstrating AI Code Healing on Web Services

def parse_user_request(payload):
    # Bug 1: Missing standard json import
    print("Parsing payload JSON...")
    data = json.loads(payload)

    # Bug 2: KeyError on missing dictionary key
    user_id = data["user_id"]
    role = data.get("role", None)
    print(f"User: {user_id}, Role: {role}")

    # Bug 3: TypeError string concatenation with int
    status_code = 200
    message = "Request processed successfully with status " + str(status_code)
    print(message)
    return True

if __name__ == "__main__":
    sample_payload = '{"user_id": "usr_9982"}'
    parse_user_request(sample_payload)
