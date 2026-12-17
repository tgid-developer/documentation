---
stoplight-id: h6gxxtpiw6yut
---

# Response codes and errors

Safeway's API uses HTTP standards for response codes. 2xx responses indicates success, 4xx responses indicates one or more errors on the client side, and 5xx responses indicates internal errors in the Safeway's server.

Some of the most common errors that may appear are:

| HTTP Status | error identifier | Description |
| ----------- | ----------------------------------------------------- | ------------------------------------------------------------------------------------- |
| 400 | BAD REQUEST | The operation could not be completed due to business rules. |
| 401 | UNAUTHORIZED | The credentials provided are invalid. |
| 401 | UNAUTHORIZED (INVALID_GRANT / UNSUPPORTED_GRANT_TYPE) | The grant type provided is not supported. |
| 422 | UNPROCESSABLE_ENTITY  | One or more fields are invalid on the request body. They may refer to missing fields, invalid fields or conflicted values (check the examples for details). |
| 502 | BAD_GATEWAY | An internal error occurred during communication with external services. |

# Examples

### Error from internal rules (400)

If any error occurred due to internal rules (E.g.: not having enough balance for a withdrawal), a 400 error will be thrown:

```json
{
  "timestamp": 1759327045732,
  "status": 400,
  "error": "Integridade de dados",
  "message": "A empresa não possui saldo suficiente para realizar essa operação!",
  "path": "/withdrawals"
}
```

### Authorization errors (401)

Unauthorized errors will be returned when the authentication fails. They may happen by using invalid login information or an expired token:

```json
{
  "error": "invalid_grant",
  "error_description": "Bad credentials"
}
```

Or by trying to use an unsupported authentication flux:

```json
{
  "error": "unsupported_grant_type",
  "error_description": "Unsupported grant type: password"
}
```

### Invalid fields (422)

When any required attributes are not informed or are invalid, the response error body will have the following structure:

```json
{
  "timestamp": 1759325817829,
  "status": 422,
  "error": "Erro de validação",
  "message": "Um ou mais campos estão inválidos.",
  "path": "/deposits",
  "errors": [
    // Errors will be listed in this field
    { ... }
  ]
}
```

Some common errors returned in the "errors" array are:

- Player code mismatch
  ```json
    {
      "fieldName": "playerCode",
      "message": "Este código do player não é igual ao código do player cadastrado com esse CPF nessa empresa",
      "description": "This player code doesn't match the registered code in this company"
  },
  ```

- OrderId conflict:
  ```json
  {
      "fieldName": "orderId",
      "message": "Este id do pedido já está registrado",
      "description": "This order id is already registered"
  },
  ```

- Invalid specific field:
  ```json
  {
      "fieldName": "email", // specific field name will be informed here
      "message": "{Email / CPF / Formato da chave PIX} inválido!",
      "description": "{Email / CPF / Format of the PIX key} is invalid!"
  }
  ```

- Missing required field
  ```json
  {
      "fieldName": "bankAccount", // missing field name will be informed here
      "message": "O campo bankAccount precisa ser preenchido!",
      "description": "The bankAccount must be filled in"
  }
  ```

### Internal communication error (502)
If an internal operation fails due to a communication problem with an external service, a 502 error will be returned. The request should be retried later.

```json
{
  "timestamp": 1759326230950,
  "status": 502,
  "error": "Erro na comunicação",
  "message": "Erro ao se comunicar com os Servidores do [Provider name]. Tente novamente mais tarde. Caso persista, entre em contato: contato@thesafeway.com.br",
  "path": "/deposits"
}
```
