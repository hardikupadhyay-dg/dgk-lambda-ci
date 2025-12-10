import json
import boto3
import os

TABLE_NAME = os.environ.get("EMP_TABLE_NAME", "DGK_Emp_Master")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    print("Event:", json.dumps(event))

    method = event.get("requestContext", {}).get("http", {}).get("method")
    path = event.get("requestContext", {}).get("http", {}).get("path")
    body = event.get("body")
    qs = event.get("queryStringParameters") or {}

    if body and isinstance(body, str):
        body = json.loads(body)

    if path.endswith("/employee") and method == "POST":
        item = {
            "Emp_Id": body["Emp_Id"],
            "First_Name": body["First_Name"],
            "Last_Name": body["Last_Name"],
            "Date_Of_Joining": body["Date_Of_Joining"]
        }

        table.put_item(Item=item)

        return {
            "statusCode": 201,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"message": "Created", "item": item})
        }

    if path.endswith("/employee") and method == "GET":
        emp = qs.get("emp_id")

        if not emp:
            return {
                "statusCode": 400,
                "body": json.dumps({"message": "emp_id required"})
            }

        res = table.get_item(Key={"Emp_Id": emp})
        item = res.get("Item")

        if not item:
            return {"statusCode": 404, "body": json.dumps({"message": "Not Found"})}

        return {"statusCode": 200, "body": json.dumps(item)}

    return {"statusCode": 405, "body": json.dumps({"message": "Method Not Allowed"})}
