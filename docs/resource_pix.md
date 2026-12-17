---
stoplight-id: mm3m5c6x1swc9
---

# Pix

<img style="width: 96px; height: auto; margin: 0 auto 48px;" src="../assets/images/logo-pix-icone-1024.png" alt="Pix - Icon" />

Pix is an instantaneous payment system created by Brazil's Central Bank, that was developed with the objective of being a safer and faster payment method.

It allows for payments and transferences with a maximum delay of 10 seconds, at any hour and any day of the week.

These transfers can be either made by pointing to a QR Code or by using a **Pix key**.

## Pix key

The **pix keys** are values registered in the bank institution, and are used for easy transferences. A user can easily register a pix key in the bank application, if it fits into one of the following conditions:

- CPF or CNPJ
- Phone number
- E-mail
- Random key

The random key can be generated in the bank application at any time. It is a random value that contains characters and numbers, and a user can have more than one random key registered. It looks like this:

<div align="center">
  dbsf730d-607c-a9fv-b9da-5931da1505f3
</div>

Just by initializing a pix transference in the bank and informing the pix key, all the informations of the destination account are received (account, agency, receiver's name and CPF).

## QR Codes and copy-paste keys

The copy-paste Pix is a feature that can be used to compact all the Pix's informations (such as the amount, pix key and description) into a text, like this:

<p align="center">01054226574684br.gov.bcb.pix0111811177100250220copy-paste key example52040000530398654041.2338802BR5914test 6008saopaulo62070503***6304E027</p>

This allows us to generate a payment request and send to someone, which can be paid in the bank application in two ways:

- Copying and pasting the code in the Pix section
- Transforming it into a QR Code, that can be scanned using the user's camera on the bank application.

These methods are very useful for easily implementing Pix payments on institutions.

To see more about how the Pix is used in our system, refer to the [deposits](./resource_deposits.md) and [withdrawals](./resource_withdrawal.md) sections
