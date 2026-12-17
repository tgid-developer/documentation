---
stoplight-id: 1hud2hqw3ebd4
---

# Webhook
###### [Back to home](./index.md)

SafeWay's webhook is a fast communication method used to receive notifications about changes of payments status, by subscribing your URL in our system.

The endpoint that will be registered to receive our notifications must be informed to us through a contact channel (by e-mail for example) in order to be added in our system. After that, you will receive the secret token that will be used for the [signature generation](#signature) (a required parameter for the validation of the webhook requisitions).

The endpoint needs to return a success status code (2xx) as a response. This way, it is considered delivered. On the contrary, the notification will be retried 15 times. If it is not delivered successfully after this, the client must send the request manually in our [re-send webhook endpoint](../reference/SafeWay.json/paths/~1webhook~1resend/post).

The same webhook configuration is used for every payment type: your registered URL and the secret you received apply to PIX and credit card notifications alike. What changes between payment types is the notification payload. PIX payments and credit card payments have different payloads, described separately below.

Every event is sent through a POST HTTPS request with a JSON payload.

<!-- <div style="width: 100%; text-align: center; background-color: #222; padding: 16px 8px; color: #fff;">
  Important: <br/>
  For automation purposes on our side, we ask that every endpoint ends with <b>"/safeway-webhook"</b>.
</div> -->


## Example of PIX Webhook

```json
{
  "orderId": "26",
  "value": 135, // Long value
  "format": 3, // Deposits only
  "date": "1677248056000",
  "status": 2,
  "statusDescription": "Received",
  "currency": "BRL",
  "playerCode": "12",
  "transactionType": 1,
  "transactionTypeDescription": "Depósito",
  "playerRegistry": "02471990878",
  "bankAccount":{
    "bankCode":"104",
    "agency":"1234",
    "accountCode":"123456789",
    "digit":"0",
    "type":"CHECKING",
    "ispb":"00360305",
    "registry":"01626242801",
    "typeDescription":"Conta Corrente"
  },
  "playerMail": "player.example@gmail.com",
  "formatDescription": "PIX",
  "transactionTypeEnum": "IN"
}
```

- **orderId**: The ID of the transaction in your system, used for identification in SafeWay.
- **value**: Amount of the transaction in cents (_**Long value**_). For the actual amount in Reais, just divide the number by 100.
- **format**: Deposits only. Format of the transference, with the possible values being:
  - 1: Bank transference <br/>
  - 2: Billet <br/>
  - 3: Pix <br/>
- **formatDescription**: Description for the transaction format. Values mentioned in the "format" attribute
- **date**: Transaction date (timestamp)
- **status**: Status of the transaction, with the possible values being:
  - For deposits:
    - 1 - Processing;
    - 2 - Received;
    - 3 - Canceled;
    - 4 - Refunded;
    - 5 - Rejected;
  - For withdrawals:
    - 1 - Processing;
    - 2 - Received;
    - 3 - Canceled;
    - 4 - Pending;
    - 5 - Rejected;
    - 6 - Refunded;
    - 7 - Pending: Waiting for documents;
    - 8 - Pending: Waiting for proof of incoming
For more details about each status, refer to [Deposits statuses](../reference/SafeWay.json/paths/~1deposits~1statuses/get) or [Withdrawal statuses](../reference/SafeWay.json/paths/~1withdrawals~1statuses/get)
- **currency**: Currency used in the transaction
- **playerCode**: Player ID in your system, must be unique
- **transactionType**: Type of the transaction. Possible values are:
  - 1 - Deposit
  - 2 - Withdrawal
- **transactionTypeEnum**: Wether the transaction is a deposit (IN) or withdrawal (OUT).
- **playerRegistry**: Registry of the player that requested the transaction
- **bankAccount**: This object contains the informations of the bank code related to the transaction (Account used for paying, for deposits; Account that received, for withdrawals):
  - **bankCode**: Bank institution identifier.
  - **agency, account code and digit**: Player's bank account informations.
  - **ispb**: Bank institution identifier in Brazil's Central Bank (Banco Central).
  - **registry**: CPF related to the account.
  - **type**: Whether it's a Checking account (CHECKING) or Saving account (SAVING).
  - **typeDescription**: Description for the account type. May be "Conta Corrente" for "CHEKING" or "Conta Poupança" for "SAVING".
- **playerMail**: Player's email 

## Example of Credit Card Webhook

```json
{
  "orderId": "ORDER-123",
  "value": 15000,
  "format": 4,
  "date": 1781889519412,
  "status": 10,
  "statusDescription": "Approved",
  "currency": "BRL",
  "customerName": "João da Silva",
  "customerDocumentNumber": "12345678909",
  "cardId": 778,
  "cardLastFourDigits": "8889",
  "cardHolderName": "JOAO DA SILVA",
  "installments": 3
}
```

- **orderId**: The ID of the transaction in your system, used for identification in SafeWay.
- **value**: Amount of the transaction in cents. For the actual amount in Reais, just divide the number by 100.
- **format**: Always 4 (Credit card).
- **date**: Transaction creation date (timestamp).
- **status**: Status of the transaction. The values you may receive for a credit card deposit are:
  - 1 - Processing;
  - 2 - Received;
  - 3 - Canceled;
  - 4 - Refunded;
  - 5 - Rejected;
  - 9 - Client refunded;
  - 10 - Approved;
- **statusDescription**: Description for the status.
- **currency**: Currency used in the transaction.
- **customerName**: Name of the customer that owns the card.
- **customerDocumentNumber**: CPF/CNPJ of the customer.
- **cardId**: SafeWay's internal ID of the saved card.
- **cardLastFourDigits**: Last four digits of the card.
- **cardHolderName**: Name printed on the card.
- **installments**: Number of installments.

> `cardId`, `cardLastFourDigits` and `cardHolderName` are only sent when the transaction uses an already saved card, or saves a new one after a successful charge. They are omitted otherwise.

### Signature
Every notification from the webhook comes with a 'SafeWay-Signature' header on each event. It contains a timestamp and one or more signatures.
The timestamp is prefixed with `t=` and each signature is prefixed with `v=`

Example of the signature header:

```curl 
curl --location 'https://my-system-url.com/safeway-webhook' \
  --header 'SafeWay-Signature: t=1280349923781,v1=6212ae337ecee32affa62cdb5gh51dad8e77a0e56eef336d0ce8e108c6vr' \
  --header "Content-Type: application/json" \
  --request POST \
  --data "{ webhookBody... }"
```

Signatures are generated using a hash based message with authentication code (HMAC) with SHA-256. <br/>
You can test and generate a SHA-256 Hash in a tool like <a href="https://www.devglan.com/online-tools/hmac-sha256-online" target="_blank">Devglan</a>.

## Validating the signature (Examples)


<!--
type: tab
title: Java
-->
```java
public Boolean isSignatureValid(String safewaySignatureHeader, String jsonPayload) {
  /* 
    Step 1: Split the signature with "," to separate the values.
    Then, split again using "=" and get the second value to get the timestamp. 
  */
  String[] headerValues = safewaySignatureHeader.split(",");

  // Checking for null values on header
  if (headerValues.length != 2) {
    return false;
  }

  String timestamp = headerValues[0].split("=")[1];
  String signature = headerValues[1].split("=")[1];

  /* 
    Step 2: Concatenate the timestamp and the request body received, 
    separated by a ".".
    Then, compute the HMAC with the function `SHA256`.
  */
  String hashcode = timestamp + "." + jsonPayload;
  String encodedHashcode;

  // Use a try-catch block to avoid blocking errors.
  try {
    Mac mac = Mac.getInstance("HmacSHA256");

    // Use the secret key sent to you in the webhook creation 
    SecretKeySpec secretKeySpec = new SecretKeySpec(secretKey.getBytes(), "HmacSHA256");

    mac.init(secretKeySpec);

    byte[] message = hashcode.getBytes(StandardCharsets.UTF_8);

    encodedHashcode = Hex.encodeHexString(mac.doFinal(message));
  } catch (Exception e) {
    throw new RuntimeException("Failed to calculate hmac-sha256", e);
  }

  /*
    Step 3: Compare the encoded signature with the signature sent by Safeway.
  */
  return Objects.equals(encodedHashcode, signature);
}
```

<!--
type: tab
title: Javascript
-->
```javascript
const crypto = require('crypto');

const secretKey = "your_secret_key_here";

function isSignatureValid(safewaySignatureHeader, jsonPayload) {

  // Step 1: Split the signature with "," to separate the values.
  // Then, split again using "=" and get the second value to get the timestamp.
  const headerValues = safewaySignatureHeader.split(",");

  if (headerValues.length !== 2) {
      return false; // Invalid header format
  }

  const timestamp = headerValues[0].split("=")[1];
  const signature = headerValues[1].split("=")[1];

  // Step 2: Concatenate the timestamp and the request body received,
  // separated by a ".".
  // Then, compute the HMAC with the function `SHA256`.
  const hashcode = timestamp + "." + jsonPayload;

  try {
      const mac = crypto.createHmac('sha256', secretKey);

      mac.update(hashcode, 'utf-8');

      const encodedHashcode = mac.digest('hex');
  } catch (error) {
      throw new Error("Failed to calculate hmac-sha256");
  }

  // Step 3: Compare the encoded signature with the signature sent by Safeway.
  return encodedHashcode === signature;
}

// Example usage:
const safewaySignatureHeader = "t=123456789,v1=abcdef123456";
const jsonPayload = '{"key": "value"}';

console.log(isSignatureValid(safewaySignatureHeader, jsonPayload));
```

<!--
type: tab
title: Python
-->
```python
import hmac
import hashlib
import binascii

secret_key = "your_secret_key_here"

def is_signature_valid(safeway_signature_header, json_payload):
    # Step 1: Split the signature with "," to separate the values.
    # Then, split again using "=" and get the second value to get the timestamp.
    header_values = safeway_signature_header.split(",")

    if len(header_values) != 2:
        return False  # Invalid header format
    
    timestamp = header_values[0].split("=")[1]
    signature = header_values[1].split("=")[1]

    # Step 2: Concatenate the timestamp and the request body received,
    # separated by a ".".
    # Then, compute the HMAC with the function `SHA256`.
    hashcode = timestamp + "." + json_payload

    try:
        mac = hmac.new(secret_key.encode('utf-8'), msg=hashcode.encode('utf-8'), digestmod=hashlib.sha256)

        encoded_hashcode = binascii.hexlify(mac.digest()).decode('utf-8')
    except Exception as e:
        raise RuntimeError("Failed to calculate hmac-sha256") from e

    # Step 3: Compare the encoded signature with the signature sent by Safeway.
    return encoded_hashcode == signature

# Example usage:
safeway_signature_header = "t=123456789,v1=abcdef123456"
json_payload = '{"key": "value"}'

print(is_signature_valid(safeway_signature_header, json_payload))
```

<!-- type: tab-end -->