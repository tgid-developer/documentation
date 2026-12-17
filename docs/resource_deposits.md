---
stoplight-id: 0r13loc83n6do
---

## Deposits
###### [Back to home](./index.md)


Click on method or description to see more informations.

#### /deposits

Method | Function |
-------|----------|
 [POST](../reference/SafeWay.json/paths/~1deposits/post)   | [Insert deposit](../reference/SafeWay.json/paths/~1deposits/post)

> When a deposit is created, the webhook of its receivement will return the user's bank account. It is important to check if the user wants to register this account in your system (or check if it already registered). If not, the deposit will need to be refunded.
>
> Check the [Handling user's bank accounts](#handling-users-bank-accounts) section for more details about this flow.

#### /deposits/{id}

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1deposits~1{id}/get) | [Returns deposit containing given id](../reference/SafeWay.json/paths/~1deposits~1{id}/get)

#### /deposits/order-id/{orderId}

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1deposits~1order-id~1{orderId}/get) | [Returns the deposit containing given order-id](../reference/SafeWay.json/paths/~1deposits~1order-id~1{orderId}/get)
 [DELETE](../reference/SafeWay.json/paths/~1deposits~1order-id~1{orderId}/delete) | [Refuses the deposit containing the given order-id](../reference/SafeWay.json/paths/~1deposits~1order-id~1{orderId}/delete)

#### /deposits/reversal/{orderId}

Method | Function |
-------|--------|
 [PUT](../reference/SafeWay.json/paths/~1deposits~1reversal~1{orderId}/put) | [Request a deposit's refund by it's order id](../reference/SafeWay.json/paths/~1deposits~1reversal~1{orderId}/put)

#### /deposits/statuses

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1deposits~1statuses/get)   | [List possible deposit statuses](../reference/SafeWay.json/paths/~1deposits~1statuses/get)

#### /deposits/formats

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1deposits~1formats/get)   | [List possible deposit formats](../reference/SafeWay.json/paths/~1deposits~1formats/get)

#### /deposits/bankCodes

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1deposits~1bankCodes/get)   | [List available bank accounts codes](../reference/SafeWay.json/paths/~1deposits~1bankCodes/get)

## Handling user's bank accounts

1. When a deposit is paid, the webhook will send an object containing details about the deposit, including the bank account used for the payment. <br/> Every user must have at least one bank account registered, that will be used for every bet-related transactions.

2. If the user doesn't have any accounts registered, or have already used another account, the bet system will need to ask them if they want to register this account. 

3. If they refuse to register it, the bet will need to request a deposit refund through the "[Request a deposit's refund by it's order id](#depositsreversalorderid)" endpoint.

4. Upon requesting a refund, the deposit will have the status of **"Requested refund"** <br/> Once the refund is completed, it will get the status **"Client refunded"**.

## Simulating payments in the Sandbox Environment:

- When generating a deposit, a URL for simulating the payment of the deposit is returned in the "paymentText" field.
- Additionally, you can access the checkout page using the URL provided in the "displayLink" field.
- The simulation URL leads to a page where you can select the deposit status, including options such as Processing, Received, Canceled, Refunded, Rejected, Paying Installments, and Pending Payment.
