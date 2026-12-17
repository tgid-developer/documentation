---
stoplight-id: 6z4illu0eb0a4
title: Introduction
---


<div style="text-align: center; margin-bottom: 32px;">
  <img src="https://i.imgur.com/O0osJe6.png" style="margin: 16px auto;" />
  <h1>SafeWay API</h1>
  <p style="font-size: 22px;">Detailed documentation</p>
</div>

<div>
  <!-- <p>Safeway is the digital payment system </p> -->
  <p>Here you will find all the documentation for the SafeWay API.</p>
  <p>Before navigating through it, its recommended that you read these general orientations:</p>
</div>

## Pix

Pix is an instant payment method from Brazil, and its the standard method used for Safeway's withdrawals and deposits.
You can read more about it in the [Pix](./resource_pix.md) section.

## Credit Card

You can also accept deposits by credit card. See the [Credit Card Deposits](./resource-creditCardDeposits.md) section.

## Authentication and security

For making requests to any endpoint, it is required that your authorization token is sent in the header "Authorization" of the requisition, and its recommended that, if your system has at least one fixed IP Address, it is informed to us, to be added to our **whitelist**. 

Safeway's authentication is made with the [OAuth 2.0](https://oauth.net/2/) protocol, and you can read more about this and the Whitelist in the [Authentication](./resource_authentication.md) section.

## Postman Collection
To see all of our endpoints and some example requests, we offer a collection of requests, which can be imported to Postman.

To create a fork of the collection, click on the button:
[<img src="https://run.pstmn.io/button.svg" alt="Run In Postman" style="width: 128px; height: 32px;">](https://app.getpostman.com/run-collection/34824422-876ae8c6-dcaf-4da8-a767-3f61d54257f4?action=collection%2Ffork&source=rip_markdown&collection-url=entityId%3D34824422-876ae8c6-dcaf-4da8-a767-3f61d54257f4%26entityType%3Dcollection%26workspaceId%3D7a20b16f-d00e-4bf3-997c-7e0e3fe067a9)


## Sandbox

For testing purposes, SafeWay has a sandbox environment, which can be accessed through the URL <b>https://test.thesafeway.com.br:9773</b>, using the tokens that were sent to you.

## Production

After the integrations and tests are finished, you can contact us to get your production credentials, which can be used to generate your access token, as explained in the [Authentication](./resource_authentication.md) section.
The production environment can be accessed through the URL <b>https://pxapi.thesafeway.com.br</b>

## Risk analysis

Safeway's system includes important risk analysis validations, which apply specific security rules to identify transactions with unusually high values or excessive request frequency.
For detailed information about rules and standard customer's limitations, refer to the [Withdrawal Risk Analysis](./resource_withdrawal.md#risk-monitoring) section. 

## Webhook

A Webhook is an optimal communication method between applications, that allows us to send and receive informations in real time.
To see more about our webhook for withdrawals/deposits, see the [Webhook](./webhook.md) section.
