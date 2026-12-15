---
schema_version: 1
article_uid: jiagoux:2022-06-08:a8a07c4e
account: jiagoux
title: Apollo太重？我选Nacos
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650363191&sn=474ade061b1fa2cefb39bf6bfafea8cb
published_at: '2022-06-08T22:28:00+08:00'
collected_at: '2026-12-16T01:10:00+08:00'
archived_at: '2026-12-16T01:16:15+08:00'
author: 架构师
digest: ''
content_hash: sha256:ad9174b792f42ec0a128d50109c9c16b91940ec13ce70f4e2478884fdc851381
short_hash: a8a07c4e
repost_of: null
---

架构师（JiaGouX）

我们都是架构师！
架构未来，你来不来？

**
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

目录

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

-

简介

-

安全性的差异

-

系统复杂度的差异

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

简介

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

前面我们分析了携程的 apollo，现在再来看看阿里的 nacos。和 apollo 一样，nacos 也是一款配置中心，同样可以实现配置的集中管理、分环境管理、即时生效等等。不过，nacos 还具备了服务发现的功能。

分析 apollo 时，我们通过四个问题展开：

-

为什么使用配置中心

-

如何设计一个配置中心

-

apollo 是如何设计的

-

如何使用 apollo

当然，我们也可以用同样的套路来分析 nacos，不过，第 1、2 个问题是一样的，没必要再讲一遍，而第 4 个问题嘛，我看官网的文档已经足够详细。所以，这篇将重点分析 nacos 和 apollo 在设计上的差异。

以下分析基于 apollo 1.8.0 和 nacos 2.1.0。

**
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

**安全性的差异**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

这里说的安全性，不是指控制台读配置中心，而是客户端读配置中心。

之前我说过，如果所有环境都共用一个配置中心，会存在安全问题。因为开发人员能拿到测试环境的配置，按理也能拿到生产环境的配置。

![图片](https://mmbiz.qpic.cn/mmbiz_png/1J6IbIcPCLb1TPXQjd2ve2icWGNgT9IASmT2aenfxicLhzQ8p4fOjAAbEPjn9b1nObc8dpNy6MBlGLPaibjBpM5bg/640?wx_fmt=png)

为了解决这个问题，一般有两个方案：

**①不同环境使用不同的配置中心。**apollo 用的就是这一种，当客户端需要获取生产配置时，运维需要在项目的启动参数中指定生产环境的配置中心。

这种方案要想可靠，生产环境的 config server 地址绝对不能泄露。可怕的是，我曾经就遇到过直接把 config server 注册到公用 eureka 上面的。

![图片](https://mmbiz.qpic.cn/mmbiz_png/1J6IbIcPCLb1TPXQjd2ve2icWGNgT9IASI1pQUVSibIjFruAFvaWfp7c3ArbwKpz0M8HSQ7r3j0ybNSocOXHL4zw/640?wx_fmt=png)

**②不同环境使用同一的配置中心，但要做好环境隔离。**nacos 则采用这一种，隔离的方案就是命名空间 + 鉴权。

和 apollo 不同，客户端去读 nacos 是需要账号密码的，当客户端需要获取生产配置时，运维需要在项目的启动参数中指定生产环境的 namespace 以及对应的账号密码。

![图片](https://mmbiz.qpic.cn/mmbiz_png/1J6IbIcPCLb1TPXQjd2ve2icWGNgT9IASqBTj4chYCW9s2r0xmLwbWpYIAYHOAY1eUUunvDXGsgXZNUwhmqRJMw/640?wx_fmt=png)

上面说到了 namespace。apollo 和 nacos 都有这个概念，不过，在 apollo 里，namespace 可以看成是一个具体的配置文件，而 nacos 里，namespace 表示具体的环境。

它们的数据模型如下图：

![图片](https://mmbiz.qpic.cn/mmbiz_png/1J6IbIcPCLb1TPXQjd2ve2icWGNgT9IASNfnEygfcvvtiaGmGC4LicXY7Pv7cZzfmr0hTR4yjCzv5ccdnkM9jOytw/640?wx_fmt=png)

使用 apollo 是通过连接不同的 config server 来区分环境，而 nacos 则通过指定 namespace 来区分。

综上，我们知道，要想确保安全，使用 apollo 时不能泄露 config server 生产环境的地址，使用 nacos 时不能泄露对应生产环境 namespace 的账号密码。

如果要说哪种方案更安全，我会更倾向于 nacos，因为相比账号密码，服务器地址会更容易泄露。

**
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

系统复杂度的差异

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

在讲 apollo 的设计时，我吐槽过，apollo 的架构太重了。

首先，它把配置中心拆成了 config service、admin service、portal，这一点我倒是可以接受。

我不能接受的是，apollo 为了实现客户端到 config service 的负载均衡而引入了过多的组件。

如图，增加了 SLB、meta server、eureka 等组件，这个我真的觉得没必要，直接使用 SLB 来做负载均衡就行。

![图片](https://mmbiz.qpic.cn/mmbiz_png/1J6IbIcPCLb1TPXQjd2ve2icWGNgT9IASVXaLialMQ8NKLgiakVdsSkutkWClF4sXVxxL3ZMzNZIvW8MyeZicOZQpg/640?wx_fmt=png)

但官方说之所以这么设计是为了避免客户端和 config service 之间的长连接给 SLB 增加过多的负担，这么说的话，，也不无道理。

不过，有一点比较好的就是，apollo 把 config service、eureka 和 meta server 打包在一起部署。

我们来看看 nacos，首先，它没有将配置中心拆成很多个服务，其次，它的负载均衡方案也比较简单，一个 SLB 就可以搞定。要知道 nacos 同样也维护着与客户端的长连接。

![图片](https://mmbiz.qpic.cn/mmbiz_png/1J6IbIcPCLb1TPXQjd2ve2icWGNgT9IASkaPBCmV6iaic6YP2l4IViaY36clMiawXKvCU8j6ddJJgPb8hdCWUpq6k5Q/640?wx_fmt=png)

那么，这两种架构哪种更好呢？我会更倾向于使用 nacos，至少中小型系统我会这么选择，因为它更简单。

不过，apollo 考虑到长连接对 SLB 的负担而增加了那么多组件，按理是经过了深思熟虑，所以，我很想知道，在大型系统中使用 nacos，是否有遇到过 SLB 瓶颈的案例。

以上基本讲完了 nacos 的结构和使用，如有错误，欢迎指正。

```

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

作者：子月生

来源：www.cnblogs.com/ZhangZiSheng001/p/16344519.html

版权申明：内容来源网络，仅供分享学习，版权归原创者所有。除非无法确认，我们都会标明作者及出处，如有侵权烦请告知，我们会立即删除并表示歉意。谢谢!

**架构师**

我们都是架构师！

![图片](https://mmbiz.qpic.cn/mmbiz/sXiaukvjR0RB58TtkIHwhn4lpsqLnZgian9d5tr1BibP7XpibGTFFib1nq9YuYq209XZUEfCOqMzepDOBbN9KD9wMSg/640?wx_fmt=jpeg)

****关注**架构师(JiaGouX)，添加“星标”**

**获取每天技术干货，一起成为牛逼架构师**

**技术群请****加若飞：****1321113940 ****进架构师群**

投稿、合作、版权等邮箱：**admin@137x.com**

```
