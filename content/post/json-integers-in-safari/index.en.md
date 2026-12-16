---
title: 'Why did the last digit of my JSON ID change in Safari?'
slug: 'json-integers-in-safari'
date: 2026-12-14T03:33:59-08:00
draft: false
description: 'A small example you can run locally to check a large JSON number before blaming the API. Includes a way to inspect the original digits on iPhone or iPad.'
categories: ['apps']
tags: ['Structly', 'JSON', 'Safari']
---

An order ends in **993** in the response and **992** in a debugging tool. Before looking at the database, check how the tool reads numbers.

Here’s a complete test case. The ID is made up, so there’s no need to paste a real customer record anywhere.

[Open the sample JSON in Safari](https://hechen.app/apps/structly/order.json) or copy the response below. After enabling Structly, reload the sample to check the formatted view.

```json
{"order":9007199254740993}
```

## Two different IDs, one JavaScript value

Run this in a JavaScript console, for example in Safari’s Web Inspector on Mac.

```js
const raw = '{"order":9007199254740993}'
const order = JSON.parse(raw).order
console.log(raw)                          // {"order":9007199254740993}
console.log(order)                        // 9007199254740992
console.log(Number.isSafeInteger(order))  // false
```

The response text still ends in 3. The default parser converts the number to a JavaScript Number. Beyond 9,007,199,254,740,991, consecutive integers can land on the same value. Converting `order` to a string now would preserve the wrong digit.

If you control the API and the field is an identifier, consider sending it as a string. That also preserves leading zeros. For a shipped API, changing a number to a string can break clients, so plan a compatible migration first.

## Check the original on an iPhone or iPad

1. Open the original file in [Structly](https://hechen.app/apps/structly/), or paste the sample above. Use the original text, before another tool has parsed and exported it.
2. Find `order` in the tree. Switch to the source view and check the last three digits. Both should read **993**.
3. For a JSON URL, open the [Safari extension setup guide](https://hechen.app/apps/structly/support/#setup-guide). Enable Structly from the Page Menu and reopen the URL. Safari still requests that URL. Formatting takes place on your device.

If the server already sent **992**, a viewer cannot recover **993**. Compare the response with the value immediately before the server encoded it. That narrows down where the digit changed.
