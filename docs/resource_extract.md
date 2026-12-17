---
stoplight-id: 0n2e6p2cqz4qd
---

# Extract

The extract resource makes it easy to list all the transactions in an easy and paginated way. By default, it will include deposits and withdrawals, and all their variations. 

### Listing

To list the transactions, use the [List extracts](../reference/SafeWay.json/paths/~1extracts/get) endpoint.

The possible filters for this resource are:

- Cpf: Filter transactions for a specific user.
- Date: Inform the initial date with "dateBegin" and/or the final date with "dateEnd" as parameters to get the transactions in between the informed dates.
- Types: Filter transactions by one or more types, informed using the type id and separated by a comma. Possible values are:
  - 1 - Deposits
  - 2 - Withdrawals
  - 3 - Fee refund
  - 4 - International deposit
  - 5 - Fee collection
  - 6 - International withdrawal
  - 7 - Exchange fee refund
  - 8 - Other refunds
  - 9 - National deposit
  - 11 - Exchange fee collection
  - 14 - Other collection
  - 16 - National withdrawal


### Export Files

On the Extract page, you can apply filters to enhance the report. You can change the transaction type to "Deposit," "Withdrawal," or other types. After applying the desired filters, you can use the export buttons to generate the report, available in two file types: .XLSX and .CSV.

**Please note that the start and end dates must be filled in, and the range between these dates cannot exceed one month.**

In the exported file, you will have the following columns:

- **data_criacao:** Moment when the transaction was recorded in the API
- **data_pagamento:** Moment when the transaction was made
- **data_liquidacao:** Moment when the transaction amount was settled in the API
- **registro: Client** identification (CPF)
- **nome:** Client's name
- **id:** Transaction ID in our system
- **id_ordem:** Transaction ID recorded in the client's system
- **valor:** Transaction amount
- **tipo:** Type of transaction, which can be any of those in the filter select
- **taxa:** Transaction fee amount
- **valor_total:** valor - taxa (amount - fee)
- **status:** Transaction status in our system
- **formato:** Transaction format (PIX, Boleto, TED)
- **id_pix:** Txid, transaction identifier in the banking institution
- **end2end:** Payment ID of the transaction


The CSV file contains a record of the exported table in each row, with columns separated by commas.

The XLSX format transforms the data into an Excel file.
