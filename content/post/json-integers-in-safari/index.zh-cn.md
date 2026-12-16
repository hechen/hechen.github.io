---
title: '在 Safari 里看 JSON，订单号的最后一位怎么变了？'
slug: 'json-integers-in-safari'
date: 2026-12-14T03:33:59-08:00
draft: false
description: '用一行 JSON 复现大整数精度问题，再在 iPhone 或 iPad 上核对接口返回的原始数字。'
categories: ['apps']
tags: ['Structly', 'JSON', 'Safari']
---

接口返回的订单号以 **993** 结尾，调试工具里看到的却是 **992**。先别急着查数据库，看看工具是怎么读这个数字的。

用下面这个虚构的订单号就能复现问题，无须粘贴真实的客户数据。

可以[在 Safari 里打开示例 JSON](https://hechen.app/apps/structly/order.json)，也可以直接复制下面的内容。启用 Structly 扩展后，刷新示例页面就能核对格式化后的数字。

```json
{"order":9007199254740993}
```

## 两个不同的订单号，读出来却相同

在 Mac 上打开 Safari 的网页检查器，进 JavaScript 控制台运行这几行。

```js
const raw = '{"order":9007199254740993}'
const order = JSON.parse(raw).order
console.log(raw)                          // {"order":9007199254740993}
console.log(order)                        // 9007199254740992
console.log(Number.isSafeInteger(order))  // false
```

原始文本的末位仍然是 3。默认的解析过程会把这个数字转成 JavaScript 的 Number。超过 9,007,199,254,740,991 之后，相邻的两个整数可能会被表示成同一个值。这时再把 `order` 转成字符串，错的那一位也会跟着保留下来。

如果你负责设计接口，而这个字段只是标识符，可以考虑直接传字符串，还能保留开头的零。已上线的接口需要先考虑兼容性，直接改类型可能让旧客户端解码失败。

## 在 iPhone 或 iPad 上核对原文

1. 用 [Structly](https://hechen.app/apps/structly/) 打开原始文件，或者粘贴上面的示例。别用其他工具解析后又导出的副本。
2. 在树状视图里找到 `order`，再切换到源码视图。两处的末三位都应该是 **993**。
3. 如果手里是一个返回 JSON 的网址，可以照着 [Safari 扩展设置视频](https://hechen.app/apps/structly/support/#setup-guide)从页面菜单启用 Structly，再重新打开网址。Safari 仍会向目标网站请求数据，格式化在设备上完成。

如果响应原文已经是 **992**，查看器就找不回 **993** 了。下一步可以对照服务端编码前的值，缩小排查范围。
