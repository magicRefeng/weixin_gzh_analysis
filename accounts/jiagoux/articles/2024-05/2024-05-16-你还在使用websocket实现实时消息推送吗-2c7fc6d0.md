---
schema_version: 1
article_uid: jiagoux:2024-05-16:2c7fc6d0
account: jiagoux
title: 你还在使用websocket实现实时消息推送吗？
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650397167&sn=3405356b2b8da45287acfdc399a1e375
published_at: '2024-05-16T22:28:00+08:00'
collected_at: '2026-12-16T01:10:00+08:00'
archived_at: '2026-12-16T01:15:55+08:00'
author: 架构师
digest: ''
content_hash: sha256:2ebe46e113b2882142178da1c29dd349a55bdafdb95057014a973084376f625d
short_hash: 2c7fc6d0
repost_of: null
---

架构师（JiaGouX）

我们都是架构师！
架构未来，你来不来？

# **
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**前言**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

在日常的开发中，我们经常能碰见服务端需要主动推送给客户端数据的业务场景，比如数据大屏的实时数据，比如消息中心的未读消息，比如聊天功能等等。

本文主要介绍SSE的使用场景和如何使用SSE。

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/wxcY9TH8dPt5SMPt33w3CowpATYTcwn18Eq5OnzrlWDBWTKF5eExhn7k2ImDIqPw8ia9733Ex65JMw4rcImYicdw/640?wx_fmt=other&amp;from=appmsg)

#

# **
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**服务端向客户端推送数据的实现方案有哪几种？**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

我们常规实现这些需求的方案有以下三种

-

轮询

-

websocket

-

SSE

###

### **轮询简介**

在很久很久以前，前端一般使用轮询来进行服务端向客户端进行消息的伪推送，为什么说轮询是伪推送？因为轮询本质上还是通过客户端向服务端发起一个单项传输的请求，服务端对这个请求做出响应而已。

通过不断的请求来实现服务端向客户端推送数据的错觉。并不是服务端主动向客户端推送数据。显然，轮询一定是上述三个方法里最下策的决定。

**轮询的缺点：**

**
**

-

首先轮询需要不断的发起请求，每一个请求都需要经过http建立连接的流程（比如三次握手，四次挥手），是没有必要的消耗。

-

客户端需要从页面被打开的那一刻开始就一直处理请求。虽然每次轮询的消耗不大，但是一直处理请求对于客户端来说一定是不友好的。

-

浏览器请求并发是有限制的。比如Chrome 最大并发请求数目为 6，这个限制还有一个前提是针对同一域名的，超过这一限制的后续请求将会被阻塞。而轮询意味着会有一个请求长时间的占用并发名额。

-

而如果轮询时间较长，可能又没有办法非常及时的获取数据

###

### **websocket简介**

websocket是一个双向通讯的协议，他的优点是，可以同时支持客户端和服务端彼此相互进行通讯。功能上很强大。

缺点也很明显，websocket是一个新的协议，ws/wss。也就是说，支持http协议的浏览器不一定支持ws协议。

相较于SSE来说，websocket因为功能更强大。结构更复杂。所以相对比较重。

websocket对于各大浏览器的兼容性↓

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/wxcY9TH8dPt5SMPt33w3CowpATYTcwn1ppva2nuXNXTnW3j8evcGDpQ75n4FB7gKtSlIvpU1P22v7yX826yg2A/640?wx_fmt=other&amp;from=appmsg)

###

### **
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**SSE简介**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

sse是一个单向通讯的协议也是一个长链接，它只能支持服务端主动向客户端推送数据，但是无法让客户端向服务端推送消息。

```

长链接是一种HTTP/1.1的持久连接技术，

它允许客户端和服务器在一次TCP连接上进行多个HTTP请求和响应，

而不必为每个请求/响应建立和断开一个新的连接。

长连接有助于减少服务器的负载和提高性能。

```

SSE的优点是，它是一个轻量级的协议，相对于websockte来说，他的复杂度就没有那么高，相对于客户端的消耗也比较少。而且SSE使用的是http协议（websocket使用的是ws协议），也就是现有的服务端都支持SSE，无需像websocket一样需要服务端提供额外的支持。

注意:IE大魔王不支持SSE

SSE对于各大浏览器的兼容性↓

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/wxcY9TH8dPt5SMPt33w3CowpATYTcwn1T6MdF0iby7wrhBO5OPmyI2HKyIKiaDgUbTojn5DkLBics8Khylqav9lJg/640?wx_fmt=other&amp;from=appmsg)

注意哦，上图是SSE对于浏览器的兼容不是对于服务端的兼容。

# **
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**websocket和SSE有什么区别？**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

### **轮询**

对于当前计算机的发展来说，几乎很少出现同时不支持websocket和sse的情况，所以轮询是在极端情况下浏览器实在是不支持websocket和see的下策。

### **Websocket和SSE**

我们一般的服务端和客户端的通讯基本上使用这两个方案。首先声明:这两个方案没有绝对的好坏，只有在不同的业务场景下更好的选择。

SSE的官方对于SSE和Websocket的评价是

-

WebSocket是全双工通道，可以双向通信，功能更强；SSE是单向通道，只能服务器向浏览器端发送。

-

WebSocket是一个新的协议，需要服务器端支持；SSE则是部署在HTTP协议之上的，现有的服务器软件都支持。

-

SSE是一个轻量级协议，相对简单；WebSocket是一种较重的协议，相对复杂。

-

SSE默认支持断线重连，WebSocket则需要额外部署。

-

SSE支持自定义发送的数据类型。

```

```

```

```

### **
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**Websocket和SSE分别适用于什么业务场景？**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

对于SSE来说，它的优点就是轻，而且对于服务端的支持度要更好。换言之，可以使用SSE完成的功能需求，没有必要使用更重更复杂的websocket。

比如：数据大屏的实时数据，消息中心的消息推送等一系列只需要服务端单方面推送而不需要客户端同时进行反馈的需求，SSE就是不二之选。

对于Websocket来说，他的优点就是可以同时支持客户端和服务端的双向通讯。所适用的业务场景：最典型的就是聊天功能。这种服务端需要主动向客户端推送信息，并且客户端也有向服务端推送消息的需求时，Websocket就是更好的选择。

# **
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**SSE有哪些主要的API?**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

```

建立一个SSE链接 ：var source = new EventSource(url);

```

####

#### **SSE连接状态**

**
**

source.readyState

-

0，相当于常量EventSource.CONNECTING，表示连接还未建立，或者连接断线。

-

1，相当于常量EventSource.OPEN，表示连接已经建立，可以接受数据。

-

2，相当于常量EventSource.CLOSED，表示连接已断，且不会重连。

####

#### **SSE相关事件**

-

open事件(连接一旦建立，就会触发open事件，可以定义相应的回调函数)

-

message事件(收到数据就会触发message事件)

-

error事件(如果发生通信错误（比如连接中断），就会触发error事件)

####

#### **数据格式**
```

-
-
-
```
`Content-Type: text/event-stream //文本返回格式``Cache-Control: no-cache  //不要缓存``Connection: keep-alive //长链接标识`
```

```

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/wxcY9TH8dPt5SMPt33w3CowpATYTcwn1qL7icZusj2xBHkiaib00cjwAysFqJYyCZxVPqYUuQlOyHDWI8iaWSdg1XA/640?wx_fmt=other&amp;from=appmsg)

SSE：相关文档，https://www.w3cschool.cn/nwfchn/wpi3cozt.html

显然，如果直接看api介绍不论是看这里还是看官网，大部分同学都是比较懵圈的状态，那么我们写个demo来看一下?

# **
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**如何实操一个SSE链接？Demo↓**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

这里Demo前端使用的就是最基本的html静态页面连接，没有使用任何框架。后端选用语言是node，框架是Express。

理论上，把这两段端代码复制过去跑起来就直接可以用了。

-

第一步，建立一个index.html文件，然后复制前端代码Demo到index.html文件中，打开文件

-

第二步，进入一个新的文件夹，建立一个index.js文件，然后将后端Demo代码复制进去，然后在该文件夹下执行

```

-
-
-
```
`npm init          //初始化npm       ``npm i express     //下载node express框架``node index        //启动服务`
```

```

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/wxcY9TH8dPt5SMPt33w3CowpATYTcwn1dMicXLxa1DQd7YVHd6ahBw6ehMD9jpSJxve9CC0fr1HpMoj23FCzooQ/640?wx_fmt=other&amp;from=appmsg)

在这一层文件夹下执行命令。

完成以上操作就可以把项目跑起来了

###

### 前端代码Demo
```

-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
```
`<!DOCTYPE html>``<html lang="en">``<head>``    <meta charset="UTF-8">``    <meta http-equiv="X-UA-Compatible" content="IE=edge">``    <meta name="viewport" content="width=device-width, initial-scale=1.0">``    <title>Document</title>``</head>``<body>``    <ul id="ul">``        ``    </ul>``</body>``<script>``
``//生成li元素``function createLi(data){``    let li = document.createElement("li");``    li.innerHTML = String(data.message);``    return li;``}``    ``//判断当前浏览器是否支持SSE``  let source = ''`` if (!!window.EventSource) {``    source = new EventSource('http://localhost:8088/sse/');`` }else{``    throw new Error("当前浏览器不支持SSE")`` }``
`` //对于建立链接的监听`` source.onopen = function(event) {``   console.log(source.readyState);``   console.log("长连接打开");`` };``
`` //对服务端消息的监听`` source.onmessage = function(event) {``   console.log(JSON.parse(event.data));``   console.log("收到长连接信息");``   let li = createLi(JSON.parse(event.data));``   document.getElementById("ul").appendChild(li)`` };``
`` //对断开链接的监听`` source.onerror = function(event) {``   console.log(source.readyState);``   console.log("长连接中断");`` };``</script>``</html>`
```

```

###

### 后端代码Demo（node的express）
```

-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
-
```
`const express = require('express'); //引用框架``const app = express(); //创建服务``const port = 8088; //项目启动端口``
``//设置跨域访问``app.all("*", function(req, res, next) {``  //设置允许跨域的域名，*代表允许任意域名跨域``  res.header("Access-Control-Allow-Origin", '*');``  //允许的header类型``  res.header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Requested-With");``  //跨域允许的请求方式 ``  res.header("Access-Control-Allow-Methods", "PUT,POST,GET,DELETE,OPTIONS");``  // 可以带cookies``  res.header("Access-Control-Allow-Credentials", true);``  if (req.method == 'OPTIONS') {``    res.sendStatus(200);``  } else {``    next();``  }``})``
``app.get("/sse",(req,res) => {``    res.set({``        'Content-Type': 'text/event-stream', //设定数据类型``        'Cache-Control': 'no-cache',// 长链接拒绝缓存``        'Connection': 'keep-alive' //设置长链接``      });``
``      console.log("进入到长连接了")``      //持续返回数据``      setInterval(() => {``        console.log("正在持续返回数据中ing")``        const data = {``          message: `Current time is ${new Date().toLocaleTimeString()}```        };``        res.write(`data: ${JSON.stringify(data)}\n\n`);``      }, 1000);  ``})``
``//创建项目``app.listen(port, () => {``  console.log(`项目启动成功-http://localhost:${port}`)``})`
```

```

###

### 效果

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/wxcY9TH8dPt5SMPt33w3CowpATYTcwn1FRNrr6cmZAvvcYAPagzibJHD8WyMYV15eCYZKecmpCEMQNqWibA0uMwQ/640?wx_fmt=jpeg)

# **
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**总结**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

**
**

-

SSE比websocket更轻

-

SSE是基于http/https协议的

-

websocket是一个新的协议，ws/wss协议

-

如果只需要服务端向客户端推送消息，推荐使用SSE

-

如果需要服务端和客户端双向推送，请选择websocket

-

不论是SSE还是websocket，对于浏览器的兼容性都不错

-

轮询是下策，很占用客户端资源，不建议使用。（不过偷懒的时候他确实方便）

-

IE不支持SSE

-

小白同学demo如果跑不明白可以私信我

对了，小程序不支持SSE哦

如喜欢本文，请点击右上角，把文章分享到朋友圈
如有想了解学习的技术点，请留言给若飞安排分享

**因公众号更改推送规则，请点“在看”并加“星标”第一时间获取精彩技术分享**

**·END·**

```

**相关阅读：**

-

[一张图看懂微服务架构路线](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650357440&idx=1&sn=c4b353d9143ab7f7ef74b122dc2f383f&chksm=83004a22b477c334645c79a76659d71586c7237cdcc13c7586a4fa7409697e7e7392d1fd425b&scene=21#wechat_redirect)

-

[基于Spring Cloud的微服务架构分析](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650353906&idx=1&sn=5cb209febf8867841d31ecb2b32a059d&chksm=83004410b477cd066f62fbdc032eec5e2057d74894dddbc5994c120393b5e6a2c104283048b5&scene=21#wechat_redirect)

-

[微服务等于Spring Cloud？了解微服务架构和框架](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650352201&idx=1&sn=ad5cbac0687d5dc3c9c314aa959c07fe&chksm=83005eabb477d7bd445342f43baaa61fa2ca5dfae7c75ef6fb3b650569e8bcefba86318aa013&scene=21#wechat_redirect)

-

[如何构建基于 DDD 领域驱动的微服务？](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650353129&idx=1&sn=73c8cb5919e18d32c21b8089646256be&chksm=8300590bb477d01dbad276ea44d04695e63b3f604d9cf0204da7e2653d37f07b9634c4368473&scene=21#wechat_redirect)

-

[小团队真的适合引入SpringCloud微服务吗？](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650352055&idx=1&sn=f9cbd707459421370aac6ac71f016052&chksm=83005d55b477d443649c5ffeb79fd371abe92a80375dc55063dcf5a2879a471bdfca84a4f37b&scene=21#wechat_redirect)

-

[DDD兴起的原因以及与微服务的关系](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650351363&idx=1&sn=de8f029590d26376f5dac6ededded2fb&chksm=830053e1b477daf7adc3a72ffd2f0f0f0c6a22030bace8cdee1fba6a2dc14e9cb5699d08741c&scene=21#wechat_redirect)

-

[微服务之间的最佳调用方式](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650351218&idx=1&sn=88c6116fa0105b90addcf4d460b99fbe&chksm=83005290b477db86bd1b6a7cb96de4f397955b1887f5ef9eee6d5393a1d6b457f8d68a64fa38&scene=21#wechat_redirect)

-

[微服务架构设计总结实践](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650350733&idx=1&sn=fec8de69cdb8df73c79b22cbdd7c0775&chksm=8300506fb477d9794e3aa90a2b19621523146c3358126d25a22df0ab386f193f9fd87292ba8a&scene=21#wechat_redirect)

-

[基于 Kubernetes 的微服务项目设计与实现](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650350395&idx=1&sn=90722cb88bc6cdfafdcdecaf9edd5f29&chksm=830057d9b477decf84744fff10e352de3e719f9b8fce8dc40a9b4c6a4a9f9b44cb2f1eddae4c&scene=21#wechat_redirect)

-

[微服务架构-设计总结](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650348667&idx=1&sn=fa8aec8cd09a448235ba0b21e27d99b4&chksm=83006899b477e18fdb56322a98f156aaa0745b35137e3c0c6bbe0a940f8a7a24a4eaf3318625&scene=21#wechat_redirect)

-

[为什么微服务一定要有网关？](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650348663&idx=1&sn=f476299d36695fead2eff2d7a29bad16&chksm=83006895b477e1831c66d7709b52a74246d97986157587a14785a51b4e23248fc1a327841a47&scene=21#wechat_redirect)

-

[主流微服务全链路监控系统之战](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650348314&idx=1&sn=84c54dd629f219ca80a157939e5c546f&chksm=83006ff8b477e6ee2c006d3f3b393c2787b110d8123927e5c3a7639bc4515dc09ccdc4eb8845&scene=21#wechat_redirect)

-

[微服务架构实施原理详解](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650346739&idx=1&sn=f9855c471d182e468d823cab80ce53f1&chksm=83006011b477e907f1641eb217f797afb1a088b8c826c152d6dd658649a4e0ec570da7396be8&scene=21#wechat_redirect)

-

[微服务的简介和技术栈](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650346693&idx=1&sn=cbb4a27496a01aaf19c651484116d55e&chksm=83006027b477e93118c61fb80b0d55dc5ff68c92e8aab67708e0ca2e9781b7eb2dc3692cd0cf&scene=21#wechat_redirect)

-

[微服务场景下的数据一致性解决方案](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650346733&idx=1&sn=7df8de06a8c29a3712c30903f4464353&chksm=8300600fb477e91956c891af0f8a6a342705332e64f7f81b59678cc729e1a4c85c919904c421&scene=21#wechat_redirect)

-

[设计一个容错的微服务架构](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650345318&idx=1&sn=beb39fcca1b8af9c8dea348398326723&chksm=83007b84b477f292c01238686e50caf4e43304a3c748f3419ed5b876197f1c4995f2a9e4bfd0&scene=21#wechat_redirect)

```

>

作者：工边页字

来源：https://juejin.cn/post/7325730345840066612

版权申明：内容来源网络，仅供学习研究，版权归原创者所有。如有侵权烦请告知，我们会立即删除并表示歉意。谢谢!

**架构师**

我们都是架构师！

![图片](https://mmbiz.qpic.cn/mmbiz/sXiaukvjR0RB58TtkIHwhn4lpsqLnZgian9d5tr1BibP7XpibGTFFib1nq9YuYq209XZUEfCOqMzepDOBbN9KD9wMSg/640?wx_fmt=jpeg)

****关注**架构师(JiaGouX)，添加“星标”**

**获取每天技术干货，一起成为牛逼架构师**

**技术群请****加若飞：****1321113940 ****进架构师群**

投稿、合作、版权等邮箱：**admin@137x.com**

```

```

```

```

```

```

```

```

```

```
