---
stoplight-id: i5l4y7y3m92yu
---

# Safeway SDK

When using the Self-hosted Payment approach, it is required to use the SDK offered by Safeway, in order to create a secured payment.

### 1. Installing the package

The Safeway SDK is available as a [package on NPM](https://www.npmjs.com/package/safeway-crypto-sdk).

```NPM
npm install safeway-crypto-sdk
```

```Yarn
yarn add safeway-crypto-sdk
```

```Pnpm
pnpm add safeway-crypto-sdk
```

### 2. Get the tokenization tokens
On your back-end, when receiving all the payment data from the user, retrieve the tokenization tokens from Safeway:

```typescript
// The SDK exports some useful types, such as the response of the tokenization endpoint
import type { TokenizationDTO } from "safeway-crypto-sdk"

// Example service on your backend. Receives the data informed by user
async function createPayment(userData) {
  const { data: tokenizationData } = axios.get<TokenizationDTO>(`${SAFEWAY_BACKEND_URL}/deposits/credit-card/tokenization`, {
		headers: {
			'Authorization': "Bearer <your token here>"
		}
	})
}
```
> **Important to know**
> The Tokenization DTO and the endpoint contains temporary tokens, which are valid only for that transaction. It is not required to handle any of its properties, as they are all handled by the SDK.

### 3. Cryptograph the card
After retrieving the tokenization tokens, it is time to create the credit card's hash using the SDK. For this, execute the `CreateCryptographedCard` function, informing the obtained tokens and the credit card object:


```typescript
import { type TokenizationDTO, type CryptographInput, CreateCryptographedCard } from "safeway-crypto-sdk"

// Example service on your backend. Receives the data informed by user
async function createPayment(userData) {
	// Retrieving the tokenization data in the first step
	// ...

	const creditCardToHash = {
		// Data retrieved from the Safeway's endpoint in the last step
		...tokenizationData,
		creditCard: {
			// Refer to the table below to see the credit card format
		}
	}
	const cryptographedCard = await CreateCryptographedCard(creditCardToHash);
}
```
#### CryptographInput.CreditCardDTO
| Property | Type | Description |
|--|--|--|
| cardNumber | string | Card number (with or without spaces) |
| cardExpirationMonth | string | 2-digits expiration month (Eg. `00`) |
| cardExpirationYear| string | 2 or 4 digits expiration year (Eg. `29` or `2029`) |
| cardSecurityCode | string | 3 digits card security code (Eg. `123`) |
| cardHolderName | string | Card's owner name | 

The `CreateCryptographedCard` method returns 3 values: `status`, `tokenizedCard` and `message`.

### 3.1. Verify the cryptography's status
The SDK can return 2 possible statuses:
| Status | Description | 
|--------|-------------|
| SUCCESS | The tokenization process worked |
| FAILED | The card was invalid |

If a `FAILED` status is returned, the user must be informed that the given card is invalid and a new one should be requested.

If the response status was a `SUCCESS`, proceed to the payment creation on the **next step**.

### 4. Creating the payment on Safeway
A successful tokenization process returns a **tokenizedCard** value. This must be inserted in the `creditCard.hash`.
```typescript
async function createPayment(userData) {
	// 1. Retrieving the tokenization data
	// 2. Creating the hash for the credit card

	const checkoutBody = {
		// ...All of the checkout creation data
		creditCard: {
			// ...,
			hash: cryptographedCard.tokenizedCard
		} 
	}
	const { data: depositCreationResponse } = axios.post(`${SAFEWAY_BACKEND_URL}/deposits/credit-card`, checkoutBody, {
		// ...Authorization token
	})
}
```
> To check the complete reference for the deposit creation endpoint and its request body, [refer to this page](../reference/SafeWay.json/paths/~1deposits~1credit-card/post).

