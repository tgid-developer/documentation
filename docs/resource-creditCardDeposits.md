---
stoplight-id: ert61ym3thmww
---

# Credit Card Deposits

A credit card deposit can be created through a SafeWay-Hosted Payment Page (Non-Transparent Checkout), through a Self-Hosted Payment Page (Transparent Checkout), or by charging a previously saved card. This page also covers card tokenization to protect sensitive data, status tracking through webhooks and queries, refunds, and chargebacks raised by end customers.

## SafeWay-Hosted Payment Page (Non-Transparent Checkout)

You create a checkout and forward the returned payment link to the customer, who enters the card data and submits the payment on a SafeWay-hosted page.

```mermaid
sequenceDiagram
    actor Customer
    participant Back as Merchant back-end
    participant SafeWay

    Back->>SafeWay: Create checkout
    SafeWay-->>Back: Payment link
    Back-->>Customer: Forward payment link
    Customer->>SafeWay: Submits card data on the SafeWay page
    SafeWay->>SafeWay: Process payment
    SafeWay--)Back: Webhook on status changes
```

## Self-Hosted Payment Page (Transparent Checkout)

Your front-end collects the card data, retrieves the tokenization data from your back-end and tokenizes the card on the client side using the SafeWay SDK. Then you send the resulting token to your back-end, which submits the deposit.

```mermaid
sequenceDiagram
    actor Customer
    participant Front as Merchant front-end
    participant Back as Merchant back-end
    participant SafeWay

    Customer->>Front: Submits card data
    Front->>Back: Request tokenization data
    Back->>SafeWay: Get tokenization data
    SafeWay-->>Back: Tokenization data
    Back-->>Front: Tokenization data
    Front->>Front: Tokenize card with the SafeWay SDK
    Front->>Back: Card token
    Back->>SafeWay: Create credit card deposit with the token
    SafeWay->>SafeWay: Process payment
    SafeWay-->>Back: Deposit creation response
    SafeWay--)Back: Webhook on status changes
```

## Tokenization

Tokenization replaces the sensitive card data with a token that is transmitted in its place, so the card data is not exposed in transit and the transaction is more secure. In the Self-Hosted Payment Page, the SafeWay SDK produces this token from the card data together with the tokenization configuration data, and your back-end sends the token when creating the deposit.

After a successful charge, the card is saved and you receive its ID. You can charge it again later by referencing that ID when creating a new deposit, without tokenizing again, which enables one-click buy and recurring charges.

## Tracking

After the deposit is created, you track its progress in two ways: webhook notifications (sent on each status change), and using the [consult endpoint](../reference/SafeWay.json/paths/~1deposits~1{id}~1credit-card-deposits/get).

## Refund

You can request a refund for an `APPROVED` or `RECEIVED` deposit. It is processed asynchronously: the deposit status is set to `REQUESTED_REFUND` and stays there until the refund is processed, then moves to `CLIENT_REFUNDED`. If the refund fails, the deposit returns to its previous status. Partial refunds are not supported.

## Chargeback

A chargeback is opened by the cardholder's issuer, not by you. If you lose the dispute, the deposit is reverted: an `APPROVED` or `RECEIVED` deposit moves to `REFUNDED`, paid installments become `CHARGEBACK` and unpaid ones become `CANCELED`. Because of this, `RECEIVED` is not a final status: a settled deposit can still be reverted by a chargeback.

## Simulating payments in the Sandbox Environment:

The [sandbox environment](./index.md#sandbox) lets you validate your credit card integration before going live. You can drive a deposit through its full lifecycle, both synchronous and asynchronous, exercising its state transitions and inspecting the statuses and response payloads your integration will handle in production.

In the sandbox you can force a deposit's result at creation time (synchronous simulation), trigger the events that in production arrive asynchronously (asynchronous simulation), and run operations such as refunds, which behave as they do in production. Each is described below.

### Simulating the synchronous result

When creating a [deposit](../reference/SafeWay.json/paths/~1deposits~1credit-card/post), you can simulate its synchronous result with the optional `simulateStatus` field, a status code. If you omit it, the deposit is approved.

| `simulateStatus` | Result |
| --- | --- |
| `10` (approved) | The deposit is approved immediately. This is the default when the field is omitted. |
| `1` (processing) | Leaves the deposit in `PROCESSING`, the state a deposit can land in when its result isn't available immediately, whether because the transaction is still being processed or because something unexpected happened and it isn't resolved right away. In the sandbox, you can then move it forward through the asynchronous flow (see [Simulating asynchronous events](#simulating-asynchronous-events)). |
| `3` (canceled) | Simulates a charge declined by the acquirer or issuer (for example, insufficient limit or an invalid CVV): the deposit becomes `CANCELED` and the request fails with an HTTP status `422`. |
| `5` (rejected) | Simulates a communication failure with the acquirer: the deposit becomes `REJECTED` and the request fails with an HTTP status `502`. |

`simulateStatus` is only accepted in the sandbox; sending it in production returns an error.

### Simulating asynchronous events

In production, some status changes arrive asynchronously after the deposit is created, and you are notified of each through a webhook. In the sandbox you can trigger them on demand with the [asynchronous status endpoint](../reference/SafeWay.json/paths/~1deposits~1{depositId}~1sandbox~1credit-card~1status~1{simulateStatus}/post) to test those flows and the webhook notifications your integration receives. Each requires the deposit to be in a specific starting status:

| Event | Code | Requires | Result |
| --- | --- | --- | --- |
| Late approval | `10` | `PROCESSING` | The deposit is approved → `APPROVED`. |
| All installments paid | `2` | `APPROVED` | Every installment is marked as paid and the deposit moves to `RECEIVED`. |
| Late cancellation | `3` | `PROCESSING` | The deposit is canceled → `CANCELED`. |
| Late rejection | `5` | `PROCESSING` | The deposit is rejected → `REJECTED`. |
| Chargeback | `4` | `APPROVED` or `RECEIVED` | The deposit is reverted → `REFUNDED` (paid installments become `CHARGEBACK`, unpaid ones `CANCELED`), following the [Chargeback](#chargeback) rules. |

The full lifecycle a deposit can go through in the sandbox:

```mermaid
stateDiagram-v2
    [*] --> APPROVED: create as approved (default)
    [*] --> PROCESSING: create as processing (1)
    PROCESSING --> APPROVED: approval (10)
    PROCESSING --> CANCELED: cancellation (3)
    PROCESSING --> REJECTED: rejection (5)
    APPROVED --> RECEIVED: all installments paid (2)
    APPROVED --> REFUNDED: chargeback (4)
    RECEIVED --> REFUNDED: chargeback (4)
    APPROVED --> REQUESTED_REFUND: request reversal
    RECEIVED --> REQUESTED_REFUND: request reversal
    REQUESTED_REFUND --> CLIENT_REFUNDED: automatic (~30s)
```

### Sandbox tokenization

In the Self-Hosted Payment Page (Transparent Checkout) flow, tokenization in the sandbox works exactly as it does in production: you call the [tokenization endpoint](../reference/SafeWay.json/paths/~1deposits~1credit-card~1tokenization/get) to get the tokenization data, then pass it to the SafeWay SDK, which tokenizes the card. Any structurally valid card is accepted (you can generate one with a [card number generator](https://www.4devs.com.br/gerador_de_numero_cartao_credito)), and you use the resulting card hash to [create the deposit](../reference/SafeWay.json/paths/~1deposits~1credit-card/post).

### Automatic refund

After you request a [reversal](#refund), the deposit moves on its own from `REQUESTED_REFUND` to `CLIENT_REFUNDED` within about 30 seconds, simulating the processing of the refund.

## Endpoints

### /deposits/credit-card/checkouts

| METHOD | FUNCTION |
| --- | --- |
| POST | [Creates a credit card checkout](../reference/SafeWay.json/paths/~1deposits~1credit-card~1checkouts/post) |

### /deposits/credit-card/tokenization

| METHOD | FUNCTION |
| --- | --- |
| GET | [Returns the card tokenization data](../reference/SafeWay.json/paths/~1deposits~1credit-card~1tokenization/get) |

### /deposits/credit-card

| METHOD | FUNCTION |
| --- | --- |
| POST | [Inserts a tokenized credit card deposit](../reference/SafeWay.json/paths/~1deposits~1credit-card/post) |

### /deposits/{id}/credit-card-deposits

| METHOD | FUNCTION |
| --- | --- |
| GET | [Returns a credit card deposit by the deposit ID](../reference/SafeWay.json/paths/~1deposits~1{id}~1credit-card-deposits/get) |

### /customers/credit-cards

| METHOD | FUNCTION |
| --- | --- |
| GET | [Lists the customer's saved cards](../reference/SafeWay.json/paths/~1customers~1credit-cards/get) |

### /customers/credit-cards/{id}

| METHOD | FUNCTION |
| --- | --- |
| DELETE | [Archives a saved card](../reference/SafeWay.json/paths/~1customers~1credit-cards~1{id}/delete) |

### /deposits/reversal/{orderId}

| METHOD | FUNCTION |
| --- | --- |
| PUT | [Request a deposit's refund by it's order id](../reference/SafeWay.json/paths/~1deposits~1reversal~1{orderId}/put) |

### Sandbox

The following endpoint is only available in the [sandbox environment](./index.md#sandbox).

#### /deposits/{depositId}/sandbox/credit-card/status/{simulateStatus}

| METHOD | FUNCTION |
| --- | --- |
| POST | [Triggers an asynchronous event on a sandbox credit card deposit](../reference/SafeWay.json/paths/~1deposits~1{depositId}~1sandbox~1credit-card~1status~1{simulateStatus}/post) |
