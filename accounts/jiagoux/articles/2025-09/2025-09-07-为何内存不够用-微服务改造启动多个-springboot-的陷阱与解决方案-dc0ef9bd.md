---
schema_version: 1
article_uid: jiagoux:2025-09-07:dc0ef9bd
account: jiagoux
title: 为何内存不够用？微服务改造启动多个 SpringBoot 的陷阱与解决方案
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650407136&sn=6230643771235e2907689783e550b80c
published_at: '2025-09-07T22:29:00+08:00'
collected_at: '2026-12-16T01:10:00+08:00'
archived_at: '2026-12-16T01:15:59+08:00'
author: 架构师
digest: ''
content_hash: sha256:58e19d285b48f95af0f6b86d30b7c286a0c52831faa40a201597c1d160686fa2
short_hash: dc0ef9bd
repost_of: null
---

架构师（JiaGouX）

我们都是架构师！
架构未来，你来不来？

在生产环境中我们会遇到一些问题，此文主要记录并复盘一下当时项目中的实际问题及解决过程。

## 背景简述

最初系统上线后都比较正常风平浪静的。在系统运行了一段时间后，业务量上升后，生产上发现java应用内存占用过高，服务器总共64G，发现每个SpringBoot占用近12G的内存，我们项目采用微服务架构，有多个springboot应用。一下子内存就不够用了，springboot出现假死了。
由于当时生产没有截图，我用本机模拟类似的情况。

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/sXiaukvjR0RAnXtLjBYKkIibdfR8vib92m7LjvPdX2PFTMEBLIavicpRicUwwHasMkykKB6Cv7TewVNfDukHh9pbZmg/640?wx_fmt=other&amp;from=appmsg)

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/sXiaukvjR0RAnXtLjBYKkIibdfR8vib92m7hZ4lphJ7NPE3yFwX7vxp2TO1rNNCMU6peCChhLeRKyOlpELfVzU7UQ/640?wx_fmt=other&amp;from=appmsg)

可以看到内存基本被使用完了，为什么Java程序会占用这么大内存呢？

## 解决步骤

**step1：jps查看进程ID或通过top**

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/sXiaukvjR0RAnXtLjBYKkIibdfR8vib92m7jXz4QZmf2vlkYzCa9xSKcKhlrpBz7qWG8wTmwdy93dSXA3iaibsuTswQ/640?wx_fmt=other&amp;from=appmsg)

**step2：jmap -heap 进程ID**

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/sXiaukvjR0RAnXtLjBYKkIibdfR8vib92m7lc4YrKGSQlV3p5aKBulYSlkMs7mouL2FdLG35evbEP1YjObBemycwg/640?wx_fmt=other&amp;from=appmsg)

可以看到Java应用的最大堆内存是4G，当时我们生产是64G的物理内存，生产Java应用的最大堆内存是12G。

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/sXiaukvjR0RAnXtLjBYKkIibdfR8vib92m7XqLFFuTBBnvNGWhAv6sMj82hb8BWrt0YP6x5uV3LIl2ZJlYibbdnP3A/640?wx_fmt=other&amp;from=appmsg)

-

• 最大堆大小（-Xmx）：通常为物理内存的1/4。

-

• 初始堆大小（-Xms）：通常为物理内存的1/64。

以下是Oracle官方对JVM默认参数的详细说明：

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/sXiaukvjR0RAnXtLjBYKkIibdfR8vib92m7XNJ6wOia8IsL8aaxprQMlXYelVZbP8JbbZLGwDeL3ibbDSeicicBtReR2Q/640?wx_fmt=other&amp;from=appmsg)

以下是对应的译文：

### 默认堆大小

除非在命令行中指定了初始堆大小和最大堆大小，否则它们是根据计算机上的内存量计算的。

#### 客户端 JVM 默认初始和最大堆大小

默认最大堆大小是物理内存的一半（物理内存大小不超过 192 兆字节 (MB)），否则为物理内存的四分之一（物理内存大小不超过 1 千兆字节 (GB)）。
例如，如果您的计算机有 128 MB 物理内存，则最大堆大小为 64 MB，大于或等于 1 GB 物理内存会导致最大堆大小为 256 MB。
JVM 实际上不会使用最大堆大小，除非您的程序创建了足够的对象来需要它。在 JVM 初始化期间分配的量要小得多，称为初始堆大小。此量至少为 8 MB，否则为物理内存的 1/64，最大物理内存大小为 1 GB。
分配给年轻代的最大空间量是总堆大小的三分之一。

#### 服务器 JVM 默认初始和最大堆大小

默认初始堆大小和最大堆大小在服务器 JVM 上的工作方式与在客户端 JVM 上的工作方式类似，只是默认值可以更高。在 32 位 JVM 上，如果有 4 GB 或更多物理内存，则默认最大堆大小可达 1 GB。在 64 位 JVM 上，如果有 128 GB 或更多物理内存，则默认最大堆大小可达 32 GB。
到这里基本上可以看出是运维人员发布Java应用时并没有设置JVM参数，而是使用默认JVM参数。导致每个Java应用占用过高。虽然是小问题，但生产上每个Java占用12G内存还是比较吓人的。

## 复盘

一般内存占用过大的排查思路：
在排查内存占用过大的问题时，一般可以采取以下思路：

-

1. 检查JVM参数： 如果在生产环境中启动Spring Boot没有设置JVM参数，使用默认的JVM配置，可能会导致性能问题和资源浪费。优化JVM参数，根据应用程序的需求和服务器配置进行调整。

-

2. 观察内存使用情况： 使用监控工具或者操作系统提供的工具，观察Java应用的内存使用情况，包括堆内存、非堆内存、垃圾回收等。

-

3. 分析GC： 如果发现内存问题，可以分析GC日志以了解垃圾回收的情况，包括频率、时间等。

-

4. 合理设置堆内存大小： 根据应用程序的需求和服务器的物理内存，合理设置堆内存的大小，避免过大或过小导致性能问题。

-

5. 考虑使用内存分析工具： 使用工具如VisualVM、MAT等，对应用程序进行内存分析，找出可能存在的内存泄漏或者大对象。

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/sXiaukvjR0RAnXtLjBYKkIibdfR8vib92m7ANhU1VFMXK29XHAEhhNt5u3sJ6vs2V4yibMVZGRA7NXO8KcaibsbrD3Q/640?wx_fmt=other&amp;from=appmsg)

如果在生产环境中启动springboot没有设置jvm参数，使用默认的JVM配置，可能会有以下几个危害：

-

• 默认的JVM配置可能不适合你的应用程序的性能需求和资源限制，导致内存溢出、垃圾回收频繁、性能下降等问题。

-

• 默认的JVM配置可能会浪费服务器的内存资源，因为JVM会根据物理内存的大小来分配堆内存的大小，而不是根据应用程序的实际需求。

因此，建议在生产环境中启动springboot时，根据应用程序的特点和服务器的配置，合理地设置JVM参数，以提高应用程序的性能和稳定性，节省服务器的资源。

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

作者：栈江湖

来源：juejin.cn/post/7303862023618707491

版权申明：内容来源网络，仅供学习研究，版权归原创者所有。如有侵权烦请告知，我们会立即删除并表示歉意。谢谢!

**架构师**

我们都是架构师！

![图片](https://mmbiz.qpic.cn/mmbiz/sXiaukvjR0RB58TtkIHwhn4lpsqLnZgian9d5tr1BibP7XpibGTFFib1nq9YuYq209XZUEfCOqMzepDOBbN9KD9wMSg/640?wx_fmt=jpeg)

****关注**架构师(JiaGouX)，添加“星标”**

**获取每天技术干货，一起成为牛逼架构师**

**技术群请****加若飞：****1321113940 ****进架构师群**

投稿、合作、版权等邮箱：**admin@137x.com**
