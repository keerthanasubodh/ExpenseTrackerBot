import os
import json
import uuid
import datetime
from decimal import Decimal
import boto3
from boto3.dynamodb.conditions import Key

# DynamoDB setup
dynamodb = boto3.resource('dynamodb')
TABLE_NAME = os.environ.get('TABLE_NAME', 'Expenses')  # Make sure your table name matches
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    # Get intent name and sessionId
    intent_name = event.get('sessionState', {}).get('intent', {}).get('name')
    user_id = event.get('sessionId', 'default-user')  # Use default if sessionId missing

    # Function to respond to Lex
    def close_response(message):
        return {
            "sessionState": {
                "dialogAction": {"type": "Close"},
                "intent": {"name": intent_name, "state": "Fulfilled"}
            },
            "messages": [{"contentType": "PlainText", "content": message}]
        }

    # Get slots safely
    slots = event.get("sessionState", {}).get("intent", {}).get("slots") or {}

    # --- ADD EXPENSE INTENT ---
    if intent_name == "AddExpense":
        # Read slot values safely
        amount_str = slots.get("Amount", {}).get("value", {}).get("interpretedValue")
        category = slots.get("Category", {}).get("value", {}).get("interpretedValue")

        # Safely handle optional Date slot
        date_str = None
        if slots.get("Date") and slots["Date"].get("value"):
            date_str = slots["Date"]["value"].get("interpretedValue")
        if not date_str:
            date_str = datetime.date.today().isoformat()

        # Validate required slots
        if not amount_str or not category:
            return close_response("Please provide both amount and category.")

        try:
            amount = Decimal(amount_str)
        except Exception:
            return close_response("Amount must be a valid number.")

        # Get month-year for grouping
        date_obj = datetime.datetime.fromisoformat(date_str)
        month_year = date_obj.strftime("%Y-%m")

        # Store expense in DynamoDB (createdAt as sort key)
        item = {
            "userId": user_id,  # Partition key
            "createdAt": datetime.datetime.utcnow().isoformat(),  # Sort key
            "category": category.lower(),
            "amount": amount,
            "date": date_str,
            "month": month_year
        }

        table.put_item(Item=item)
        return close_response("Thank you, your data stored successfully.")

    # --- GET TOTAL INTENT ---
    elif intent_name == "GetTotal":
        # Query all expenses for this userId
        response = table.query(KeyConditionExpression=Key('userId').eq(user_id))
        items = response.get('Items', [])

        if not items:
            return close_response("No expenses found yet.")

        # Calculate totals per category
        totals = {}
        for i in items:
            cat = i.get('category', 'unknown').capitalize()
            totals[cat] = totals.get(cat, 0) + float(i['amount'])

        # Format the response
        summary = ", ".join([f"{k}: ₹{v}" for k, v in totals.items()])
        return close_response(f"Your total spending so far — {summary}.")

    # --- UNKNOWN INTENT ---
    else:
        return close_response("Sorry, I didn’t understand that.")
