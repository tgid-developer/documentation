---
stoplight-id: dg44l1lurkn3y
---

# Withdrawals
###### [Back to home](./index.md)
Click on the method or description to see more informations.


#### /withdrawals

Method | Function |
-------|--------|
 [POST](../reference/SafeWay.json/paths/~1withdrawals/post)   | [Insert withdrawal with bank account or Pix key](../reference/SafeWay.json/paths/~1withdrawals/post)

#### /withdrawals/pix-key (deprecated)

Method | Function |
-------|--------|
 [POST](../reference/SafeWay.json/paths/~1withdrawals~1pix-key~1{type}/post)   | [Insert withdrawal with pix-key](../reference/SafeWay.json/paths/~1withdrawals~1pix-key~1{type}/post)

#### /withdrawals/{id}

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1withdrawals~1{id}/get) | [Return withdrawal with the given ID](../reference/SafeWay.json/paths/~1withdrawals~1{id}/get)

#### /withdrawals/order-id/{orderId}

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1withdrawals~1order-id~1{orderId}/get) | [Returns the withdrawal containing given order-id](../reference/SafeWay.json/paths/~1withdrawals~1order-id~1{orderId}/get)
 [DELETE](../reference/SafeWay.json/paths/~1withdrawals~1order-id~1{orderId}/delete) | [Refuses the withdrawal containing the given order-id](../reference/SafeWay.json/paths/~1withdrawals~1order-id~1{orderId}/delete)

#### /withdrawals/statuses

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1withdrawals~1statuses/get)   | [List possible withdrawal statuses](../reference/SafeWay.json/paths/~1withdrawals~1statuses/get)

#### /withdrawals/key-types

Method | Função |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1withdrawals~1key-types/get)   | [List possible withdrawal pix-key types](../reference/SafeWay.json/paths/~1withdrawals~1key-types/get)

#### /withdrawals/bankCodes

Method | Function |
-------|--------|
 [GET](../reference/SafeWay.json/paths/~1withdrawals~1bankCodes/get)   | [List possible bank account codes](../reference/SafeWay.json/paths/~1withdrawals~1bankCodes/get)


## Risk Monitoring

For each transaction performed on Safeway, a maximum operation limit is defined for the customer.
In most cases, this limit is set to 25,000 per transaction.

For withdrawal operations, additional rules are applied.
If any of the following conditions are met, the user will be temporarily blocked, the pending withdrawals will receive the status **PENDING_RISK**, and a risk analysis will be initiated:

- The same CPF submits 10 withdrawal requests within 30 minutes.
- The same CPF attempts to withdraw more than 50,000 within a single day.

When a transaction is flagged for risk analysis, the Safeway team will contact you to confirm the pending operations.

These security checks can be disabled upon formal request via email.

> #### **Useful Tip**
>
> It is also possible to see these transactions in the panel, filtering by the status "Pendente: Análise de Risco":

<img style="margin: 24px auto 48px;" src="../assets/images/pending-list.png" alt="List example" />

<picture>
  <img style="margin: 24px auto 48px;" src="../assets/images/pending-withdrawal.png" alt="Panel example" />
</picture>
