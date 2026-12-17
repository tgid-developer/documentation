---
stoplight-id: w8fw1ndsbgmzx
---

# Authentication
###### [Back to home](./index.md)

In every request to our API, an access token is required to be passed in the request's header. We use the OAuth 2 protocol. In this page, we'll see how to get this token.

## Whitelist
If your system has one or more fixed IP addresses, they can be informed to us. This way, it can be added to our **Whitelist**, greatly improving security by blocking deposits and withdrawal requests from unknown IPs.

## Credentials generation

To generate the access token, you must have your **client_id** and **client_secret**. These informations are received internally, directly with us, along with the username and password.

> **Attention:** The **secret_id** will only be sent once, and must be kept with safety.

With the client_id and client_secret, we must generate a Basic token. This can be done in a Basic Header generator, such as [blitter.se](https://www.blitter.se/utils/basic-authentication-header-generator/).

## Authorization

Having the authorization header, you can now make a request to our endpoint to get your token, with the following parameters:

**Endpoint**
Environment | Link 
---------|----------
 Production | https://pxapi.thesafeway.com.br/oauth/token
 Tests | https://test.thesafeway.com.br:9773/oauth/token

**Method:** POST

**Header:** Authorization: Basic (generated above)

**Body type:** form-data
Key | Value | Description
---------|----------|---------
 username | string | Client's username
 password | string | Client's password
 grant_type | string | password

Response:
```json
{
  "access_token": "9f85ac3e-3f6e-4954-a4a3-0e998b0777a4",
  "token_type": "bearer",
  "expires_in": 35999,
  "scope": "foo read write",
  "profile": "[ROLE_COMPANY]"
}
```

The **access_token** response is the token that must be passed in the authorization header of every other request, as `Bearer {accessToken}`

### Request example in Curl

```json
  curl --location 'https://apiLink/oauth/token' \
  --header 'Authorization: Basic dXNlcm5hbWVUZXN0OnBhc3N3b3JkVGVzdA==' \
  --form 'grant_type="password"' \
  --form 'username="usernameTest"' \
  --form 'password="passwordTest"'
```