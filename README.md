# ExpenseTrackerBot

## Overview

An AWS Lex chatbot that allows users to track expenses. Users can add expenses with amount, category, and date, and get total spending per category. Data is stored in DynamoDB.

## Features

- Add expense: "I spent 200 on food"
- Get total spending: "What is my total spending"
- Monthly categorization of expenses
- Serverless architecture using AWS Lambda

## Tech Stack

- AWS Lex
- AWS Lambda (Python 3.13)
- AWS DynamoDB
- Python (boto3, decimal, uuid)

## How to Deploy

1. Create DynamoDB table `Expenses` with:
   - Partition key: `userId` (String)
   - Sort key: `createdAt` (String)
2. Create Lambda function and upload `lambda_function.py`
3. Connect Lambda to Lex bot as code hook
4. Test in Lex console
