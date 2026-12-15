---
schema_version: 1
article_uid: jiagoux:2021-04-10:52d2ae4b
account: jiagoux
title: 基于 Kubernetes 的微服务项目设计与实现
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650350395&sn=90722cb88bc6cdfafdcdecaf9edd5f29
published_at: '2021-04-10T22:28:46+08:00'
collected_at: '2026-12-16T01:10:00+08:00'
archived_at: '2026-12-16T01:16:24+08:00'
author: 架构师
digest: ''
content_hash: sha256:a1f8323fc0e96f1dbe06b3a05c147c80b81549b1810578d4f7244402ebd56ce9
short_hash: 52d2ae4b
repost_of: null
---

架构师（JiaGouX）

我们都是架构师！
架构未来，你来不来？

随着互联网的发展，后端服务和容器编排技术的日益成熟，微服务成为了后端服务的首选，Kubernetes 也已经成为目前容器编排的事实标准, 微服务拥抱容器时代已经来临。笔者结合自己的经验，写了这篇微服务+ Kubernetes 入门宝典，希望能够抛砖引玉。能让大家了解 微服务和 Kubernetes 如何配合。上卷主要描述 微服务设计，项目实现，kubernetes 部署，微服务的部署 高可用和监控 这几个部分。下卷计划讨论服务化网格和数据持久化, 有状态服务，operator 这几部分。本文由我独立完成（ppmsn2005#gmail.com）如有任何错误，是我个人原因，请直接和我联系，谢谢！您可以在 https://github.com/xiaojiaqi/deploy-microservices-to-a-Kubernetes-cluster 找到本文的全文和相关资料。

本文会从设计开始，设计一个简单的前后端分离的项目，并将它部署在 kubernetes 集群上，期间我们将关注微服务和 kubernetes 配合的各个方面，并且从 系统的可用性，可靠性、强壮性、可扩展进行讨论，最终设计一个可以真正实用的系统。

整体上我们从4个章节描述这个目标，分别是：

第一章：微服务项目的设计

第二章：微服务项目的具体实现

第三章：kubernetes的部署

第四章：微服务高可用部署及验证

>

微服务是一种设计思想，它并不局限于任何开发语言，在本例中我们选择java的spring boot 框架来实现微服务。微服务之间的 RPC 方案也很多，我们这里选择RESTFUL 这种最常见的方案。为了项目的简洁，项目也没有涉及数据库和缓存，配置中心相关的内容。我们主要注重项目的设计思想实践和项目改进。

## 第一章：微服务项目的设计

### 1.1 微服务设计的思想

首先我们简单地回顾一下微服务，微服务的定义当来自 Martin flowerler https://martinfowler.com/articles/microservices.html 一文，借用大佬的一张图 描述了微服务最本质的东西。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNib3FRVPzEicAKpYpLa1ZLibqb5NrVFto1z9fgcbhVZvqwBRiaQLxDX0Xqg/640?wx_fmt=png)

微服务把各个功能拆开了，每个模块的功能更加独立，也更加单一。每个模块都独立发展，可以说做到了功能的高内聚，低偶合。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNU0G68u8v4Tf1EHnTwHpGexd84rsk3X1jKCC2xxFkG0Zrqcf1daq2oA/640?wx_fmt=png)

再借一张，这样数据库也被彻底拆分开了。一个巨大复制的单体数据库也按照功能拆成了小的独立数据库。

微服务就是这么简单吗？当然不是，里面有很多细节需要考虑，纸上得来终觉浅,绝知此事要躬行。这次让我们开始从0开始真正的设计整套系统。

### 1.2 实践设计和改进

现在我们要设计一个最简单的微服务架构。为了更贴近真实的业务。我们假设这个系统是这样的。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNCF02ib0EVYcJyW46CFicTib4hlFRKiaRXCGxca5Chj3pjrkWuXYRNglEPA/640?wx_fmt=png)

整个系统的前端是一个有着前后端分离站点，用户访问了www.demo.com 这个前端站点,通过前端页面发起请求，www.demo.com 服务器将请求发往a.demo.com.  然后a.demo.com 再请求b.demo.com ，b.demo.com 再请求 c.demo.com。c.demo.com 将结果返回后，不断返回，最终显示在前端站点，完成微服务的全套调用流程。[ 一般业务系统 在前端和微服务直接还存在一个网关部分，网关一般用于鉴权，请求分类，监控等功能， 这里因为比较简单，所以省略了这个部分]

最终我们将这套架构将部署在kubernetes 上，开始真正的服务用户。

### 1.3 改进项目

从图一我们可以看到这是一个非常简单而单薄的架构，存在很多问题，我们需要不断地解决它们。下面我们开始改进项目。

首先，我们要解决节点的可靠性。在图一所有的节点都只有一个实例，任何节点的崩溃都将造成项目无法运行，在真正的项目中这是不可接受的。怎么解决呢？当然是多个实例

#### 1.3.1 加入多实例及注册中心
![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNQFZPIJdG95HPwSZvdbA4sM8HC2nL90UZxicpXOicV7grAMibX33LXfPWQ/640?wx_fmt=png)

我们将各个模块的实例数目增加，多个实例才能保证整个系统的可靠性。如果一个实例有问题，我们还是可以其他相同的实例进行服务。

但是多个实例又带来一个问题，各个组件之间如何定位呢？如果有10个b.demo.com 实例，它的上下游又该如何找到它们呢？解决方案之一是注册中心。注册中心解决的是应用之间的寻址问题。有了它，上下游之间的应用可以相互寻址，并且获知那些实例是可用的，应用挑选可用的实例进行工作。注册中心的方案很多，有eureka，zookeeper, console, Nacos 等等，关于讨论各种注册中心是AP、CP的区别，优劣的文章很多，这篇文章不是一篇微服务的开发教程，我们选择比较常见的eureka为演示的注册中心。

注：在kubernetes 中部署微服务，对注册中心是没有任何限制的。所以不要被某些文章误导，按照这篇文章做，你完全可以做到代码零修改，直接在kubernetes 上运行。

#### 1.3.2 监控系统 Metrics

在完成了注册中心的功能后，虽然整个系统可以运行了，我们会发现没有应用监控的情况下，我们对系统运转状态是完全摸黑的，这样相当于盲人骑马，非常危险。我们需要知道所有微服务运行的状态，必须将各个微服务的状态监控起来，只有这样才能做到 运筹帷幄，决胜千里。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNEAe0XlBtmSNyx9bwXTApMHjEoZUhISsTI8tZI8d2HyC7PLfgn8D2Ww/640?wx_fmt=png)

在这里，我们选择使用Prometheus和Grafana这套监控组合。Prometheus + Grafana是一个比较常见的组合, 基本是现在容器监控的标准配置。

在kubernetes 上，我们需要每个微服务的实例里开启监控数据到导出功能。同时利用 Prometheus 的自动发现功能， 这样Prometheus 可以将数据收集存储起来。这里的数据包括每个应用的各项指标比如内存大小，200错误数目，500错误数目, JVM里线程数量，GC时间大小。配合granfana的聚合显示能力，我们可以直观地对整个系统有完整把控。在应用开发过程中，我们只需要在代码里加入一个类库就可以实现信息的导出，不需要专门写代码。

#### 1.3.3 日志系统 logging

目前已经有了监控，日志还有存在的必要吗？当然 下面这个图就反应监控的3个维度。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNCibP6QkFibUxR4NuDOB0wg8icvW91kUbbLrWM8J2Gtj92Z8bz2pNHdicPA/640?wx_fmt=png)

这3个维度分别是Mertics Tracing 和logging

Metrics  主要就是指刚才说的监控，它主要反应的就是一个聚合的数据，比如今天200错误是多少，QPS是多少？它指的是一段时间内的数据聚合。

Logging 就是我们现在讨论的日志。的它描述一些离散的（不连续的）事件。比如各个系统里的错误，告警。所以我们需要将日志收集起来。

Tracing 则关注单次请求中信息。我们关注请求的质量和服务可行性，是我们优化系统，排查问题的工具。

说到了日志，在一个分布式系统，日志是非常重要的一环。因为微服务和容器的缘故，导致日志收集不是这么简单了。因为在kubernetes 里 容器的销毁和重启都是经常可能出现的，我们需要第一时间就把日志收集起来。

日志收集的方案有很多，有些方案是在本地启动一个收集进程，将落地的日志转发到kakfa组件再转发日志中心，也有的方案是直接写到kafka组件直接进入日志中心。两者各有优劣。

在这里，我们的方案选择了后者。我们简单地利用一个组件将日志直接打入kafka 组件。这种方案的好处是我们日志不再落地，日志IO被消除了，日志的存储也和容器做到了分离。我们再也不用担心日志IO对宿主机造成的系统压力了。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNXWYD32cndcjKDibcPPHTUlJ0iczkbPkib3FmOB9It6CGBlRVIGe4T5cyg/640?wx_fmt=png)

#### 1.3.4      追踪系统 Tracing

刚才我们讨论了监控 (Metric)和日志(Logging)，还有一个维度就是追踪(Tracing).

随着微服务的实例越来越多，有一个很现实的问题出现了，当大规模分布式集群出现了，应用构建在不同的容器集群里、有可能布在了几千台容器里，横跨多个不同的数据中心。因此，就需要一些可以帮助理解系统行为、用于分析性能问题的工具。这该怎么解决呢？可以看看google的论文 google dapper

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNqpRQ0LM4Uwu1fAcVWM8V9xbv0ov4Y41KjvaSNDGG4Mt6nhQOFSZL2w/640?wx_fmt=png)

Google 的论文描述一种解决办法，我们一般称作APM(Application Performance Monitor). 它把一次调用加入一个独立无二的标记，并且在各个系统里透传标记，从而达到追踪整个消息处理过程的能力。市面上大多数实现都是基于这一思想,可选方案的有很多，如 cat pip, zipkin, skywalkin。它们有需要代码注入的，有无注入的。关于他们的优劣也有很多文章评述。在这里我们选用zipkin 。Zipkin 需要在项目中加入一个库，并不需要写代码，这对业务的入侵做到了很少，非常方便。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNOhGCnoI7sT3oJyFojzb2u2lO7eBub1zE980cibRbPtVtapQ2jGzwKSQ/640?wx_fmt=png)

#### 1.3.5 流量控制

你认为这一切就完了吗？当然不是，微服务里还有一项非常重要的功能：流量控制，我们还没有做。

当海量的请求来临的时候，我们可以用增加容器数量的办法来提高我们的服务能力，但是简单地添加实例是很危险的，因为整个系统的服务能力是被系统短板所限制的，简单地添加实例，并不是总能起到提高服务能力的作用。反而可能引起反作用，最终导致整个系统的崩溃。

我们对整个系统的负载容量是有一个设计的，当超出我们设计的能力时，我们需要对多余的请求说No。相应的方案分别是熔断、限流和降级。目前java领域的这方面的hystrix，sentinel 在这方面都做得很好。Sentinel 在阿里接受了考验，并且使用起来也很简单，所以我们选它。现在我们在整个系统里加上一个流量控中心。这样一个基本完整的 可靠的 高可靠的系统就基本完成了。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNibeiabwrcEzOzJjbPDOFEuDjBIh6YJV7iatL5wF4nE7icQRRDoTB7aGBHg/640?wx_fmt=png)

（在实际开发中，其实还有最关键的配置中心（apollo)，数据库（db）,缓存(redis) 等组件， 服务化网格， 我们可以把这些组件暂时放在kubernetes 之外，仍然是可以起到同样的效果）

好了设计部分，先到这里，开始实现。

## 第二章：微服务项目的具体实现

从 前端向后端开始实现

### 2.1 前端站点

前端站点的逻辑很简单，就是显示一个页面，页面中有一个按键。当你点击按键的时候，前端页面发起ajax请求，访问前端站点本身的一个接口，这个接口被nginx代理，转发到a.demo.com 微服务上，a. demo.com 微服务再将请求转发到b. demo.com, b. demo.com 再将请求转发到c. demo.com. 最终将结果返回给前端。前端站点再将结果显示在页面上。我们通过结果显示，就能知道 这次请求通过了那些服务器，每台服务器的服务运行时间大概是多少。

前端站点代码 大体如下：

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVN6cbkab58euBuu6z0Kr5ztznUxncGrC0SOOCicicozp6v2v8mZBmvRsEg/640?wx_fmt=png)

然后看a、b、 c 应用部分的java代码，这就是个普通的多模块Maven项目。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNwXL84LaCGtx2Q9NnicGia20Rbd3iaMkutnRu5Yft584IZm0uO6H1WZX4g/640?wx_fmt=png)

项目很简单，分成了3个部分，一个是注册中心，也就是利用eureka实现注册中心服务，另一个则是基础库项目，大部分功能都在这里实现，最后则是各个微服务项目，微服务项目只需要简单调用基础库就能完成。

### 2.2 注册中心

注册中心的代码非常简单，只需要加一个简单的声明

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNHujNcNAVbKK73mORQR3w4tNs88jvHwWT2u7mOrNnnaOG29GIfCbGtQ/640?wx_fmt=png)

这是注册中心的配置文件，在kubernetes集群里运行时，我们会运行3个节点组成高可用的注册中心集群。这时 这个配置项需要相应的修改。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNUzGFHNLQawWdZz776ibHyL99EIzQr3V3q12njNSg4UHWuDVF5SJibVHw/640?wx_fmt=png)

### 2.3 基础库
![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNTNibwLjia52Eh0ibbawBZwdhiaghRNmuyoRRjn8PzqkYdNmJnC1qG05YrA/640?wx_fmt=png)

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNmN1He0rdUROE2h3MJADDEeUG9CA6rgdHdqic3kSXroSXN7ejic2pDnqw/640?wx_fmt=png)

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNvtfGOoCf1eUchrqeO3SVvtoqicTe0dxUrWFMdibPbXhO9EulxF1jZoTA/640?wx_fmt=png)

在基础库项目里，我们将很多的依赖都放在里面，这样应用项目只需要简单依赖基础库就可以，能够做到统一修改。

同时我们也可以看到大部分依赖库只需要加入就可以，并不需编写代码就可以工作，这让开发工作变得轻松。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNDMtB9XyibWnnkYoRib9o4lia51sCTliaxJQ4iaicSecI8KRJlPdV3l4eHn1Q/640?wx_fmt=png)

对于微服务的返回结果，我们做了一些美化格式。这样可以在检查结果时，比较容易。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNSkSr2Mdd8HnjYT2NcicLuJxfCVJSXlnYrWdyfKJTUGlUXdDCWNRhv2g/640?wx_fmt=png)

简单的定义了一些返回的结构，可以通过这些结构，微服务可以把处理时的时间戳，线程号，实例ip这些信息返回出来。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNbL56KLdpYROwYficqQPEVfFJJxY2NVH5BqTJMicl35ouibnm6s9onLAibg/640?wx_fmt=png)

基础模块的日志实现，从github 找的例子简单地进行了修改。（简单实现，不要用于生产）这时我们利用logback.xml 的配置，可以选择我们是把日志写入本地磁盘还是直接写入kafka.

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNyJZKqLtQrQGLRBiauWEmlUehGXhjTdlLiaiceWA7eKdC9spqDSxuL0Qcg/640?wx_fmt=png)

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNmauzYxzo6KUMdhjCIF0H4aCfoib8vJGojkz9GFdOnnf7Pm6Gwq3pHhA/640?wx_fmt=png)

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNde1kctNO79BKYoG5PT0pia8OvEPxL2ZvMkXJTftAm0IJ4My8A07Iatg/640?wx_fmt=png)

2.4 a.demo.com b.demo.com c.demo.com 应用实现

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNPTHGp8cFC9T88ENcE2N0tl8dO6phZs74AxJk7NicpTGpGlXcDZXhE0g/640?wx_fmt=png)

实现很简单，只是简单地调用基础库就可以了。注意 每个应用需要实现一个探活接口 /hs. 这样kubernetes 系统可以通过这个接口来探活，获知你这个应用是不是准备好了，能不能接入流量。否则 你这个应用可能还在启动过程中，但是流量已经接入了，那么肯定会出问题。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVN64KKicdrQwUKSb7UNMOkGricOiaNNniaCOUOJdpyA72icc2pvHqccFBcl5g/640?wx_fmt=png)

在每个应用的配置里，我们都预置了各个配置的项目，在本地运行的时候，我们可以填注入本地的配置，在kubernetes 里 以容器形式进行运行，我们可以利用yaml来动态地修改它们，做到2种情况下完全兼容。

## 第三章：kubernetes的部署

在完成应用的编写后，我们需要安装kubernetes系统了，如果已经有kubernetes 集群的，就可以直接跳过这个部分了，请看下一章。除了kubernetes 集群以外，你还需要Prometheus and Grafana这样的监控组件。所以这里我推荐一个牛逼的安装工具，和所有现有的Kubernetes 安装工具比，它是最好的，没有之一。

它的名字是 K8seasy, 它的优点在于

-

可以一键安装整体kubernetes 系统，无需了解任何背景知识

-

所有的镜像都已经内置，不会因为下载镜像失败而导致失败

-

安装支持各种不同版本kubernetes版本

-

安装的服务是二进制版本的，非容器版本, 稳定高效

-

支持安装3节点 高可用的生产环境集群

### 3.1 安装过程

下载K8seasy，官方主页 https://github.com/xiaojiaqi/K8seasy_release_page

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNNGJf7bgdPWhFKStud68k1XVajTohQ0GorQutkfYJ2MBQTXO9uUkofQ/640?wx_fmt=png)

安装下载页：http://dl.K8seasy.com/

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNc8SHCrsJfoOqqbv9XIibwFkN9r5FToaqHsU7L1jJMyqsujds7L6cAhw/640?wx_fmt=png)

将3个安装文件都下载下来， 其中 pack.2020.10.02.bin 和installer 都是安装文件， kubernetes-server-linux-amd64.tar.gz 是kubernetes 的官方软件包，你可以自己选择一个最新的版本。

如果要选择一个其他版本的kubernetes

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNtRjpUHgdKrz7CBsY5SzXZWibsqW9MDUeZibBUAvBo6A5Cb7h9GicyjFWA/640?wx_fmt=png)

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNDlj27ibHEJvxfupicicWr5azpycVaCglbicicdMgM4YyaAdG9PZP7ud3tibA/640?wx_fmt=png)

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVN6e9WqwYeDd5YD7RyykXjql5Kw5vdO8gJ94QDs0x903NH0m7w60iabBw/640?wx_fmt=png)

安装的过程很简单，2条命令即可，这里我们假设 需要安装Kubernetes的网络为 192.168.2.0, master 主机为192.168.2.50

#### 1 创建密钥

sudo ./installer --genkey -hostlist=192.168.2.1

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNB3GhfX8srgMicxiboD4NAhQGPPfHx7Szjn3Fmt0l5qyZuVibnjoOk1fuw/640?wx_fmt=png)

#### 2 创建集群

sudo ./installer   -kubernetestarfile kubernetes-server-linux-amd64v1.18.2.tar.gz -masterip 192.168.2.50

稍等一会儿 就能看到类似如下输出

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNiaic2ENu232OuQUhSA7LTaOVJMdPEkUM8yZIoItYLeK9mpIadgMBTgMg/640?wx_fmt=png)

就这么简单，一个Kubernetes已经装好了。此时相关的所有监控已经被完全安装好了。

#### 3. 各项监控

以master 节点为 192.168.2.50 为例子

http://192.168.2.50:10000 可以直接打开dashboard, 对整个集群有一个全面了解

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNolsAyFE67DSQvdrypRnsmmlbHLxqSqc4fcWThxCbRcvHk5pvtRYEtA/640?wx_fmt=png)

打开 http://192.168.2.50:8080  可以直接访问alertmanager

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVN0ZVt8lUIib8FmoibpwdicVNTyWbwCJiaGZwsrib2YU9uOwDn2iaxPRZyLP7A/640?wx_fmt=png)

打开 http://192.168.2.50:8081 你可以直接使用 Grafana (用户 admin, 密码admin)

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNgycNxm1Zibpvhr7bk2KGlYsV0l9Pk8ekgb4Wae9icM4mkj7enstsNaWQ/640?wx_fmt=png)

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNANe5iaHmMwux6tlxf1abG2Fo0ZV2vAL7ISMkyQRX0eH4qooSY8ONy5A/640?wx_fmt=png)

打开 http://192.168.2.50:8082 你可以访问 Prometheus.

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNibBbL0ebc1ST1pFiaB918pmY6fYXSJcYDTvwrjFwOsgQHBGiaZee5jhLA/640?wx_fmt=png)

所有的配套都已经安装好了。

#### 4. 多套环境监控

这一切就完了吗？当然不是，为了支持多集群管理，再推荐一个工具。刚才我们说到直接使用 http://192.168.2.50:1000 这个页面可以直接管理整个集群，但是在公司里如果有多个集群，该如何管理呢? 别担心，K8seasy 已经有对应的解决方案

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVN4goReLIegKibmMyibzZdE7xzum1HBHSiaXUvMxAuCuculPP7iaM0VI8s9A/640?wx_fmt=png)

仔细看刚才的安装好的日志，里面提示你 专门生产了一个 lens.kubeconfig 的配置文件， 并且有一个 域名和 ip 的对应表。这时候，你只需要 首先在本地Host 文件里加入这个对应

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNBehc4CZXDBlxJhKiaNg4s9zibNRp8UmqAfedfCpNqp4DLOHniarQNThRg/640?wx_fmt=png)

然后去 https://Kuberneteslens.dev/

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNN9hU0d7mC44CjAxh2vLUJibN2ndXJW2FCBQ6RbhdZN3H75EnXibiaKiaiag/640?wx_fmt=png)

下载一个lens的安装包。安装lens以后，你只需要将 `lens.kubeconfig` 导入到lens里

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNkGtS0kkHLA6fgasd9KBpdd2M5icKnGR8AcyGO3Kg3p62YmSp5Zdvriaw/640?wx_fmt=png)

导入完成后，你就可以远程管理这个集群了。这样有多个集群，你也可以只用一套lens 进行管理了。

Lens的界面优美，使用方便，快试试吧。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNpZnPWnB5DV8YFTAwNch4jmWpgOxOZ2EGHs1Fr6IsYKT4RysUUH8tQA/640?wx_fmt=png)

好了 Kubernetes 的安装完成了。当然了K8seasy 的功能是非常强大的，你可以用 `sudo ./installer -h` 查看帮助， 也可以使用 `sudo ./installer -demo` 查看各种场景的安装帮助。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNlqGftnL78nPktYiawDiaU1B8olV2t08QOhnYRN0nsDVmicibRW3ibD7P3Ig/640?wx_fmt=png)

## 第四章：微服务高可用部署及验证

Kubernetes 装好了，现在开始将微服务部署上去了。我们刚才的代码只是Java 源码，我们还需要将它们编译成Jar包，然后再打成docker 镜像才能部署，这部分比较简单，所以我不演示如何完成了，我将相关的Dockerfile 和 最终Yaml 都放在Github 里了，在开始开发时，我提到将日志写入Kafka, 所以有2套配置，一套使用了Kafak 一套没有使用Kafka。请注意区别，有因为没有Kafka 比较容易实施，我这里就演示没有Kafak的版本。这样所有只要有一台Linux 就可以保证将整个流程实施成功。

### 4.1  服务部署上去

依次运行每条部署Yaml的命令即可，不需要做其他的操作。

注意，镜像在Docker-Hub, 可能需要一定时间能下载。

运行后在 Dashboard 查看，你可以看到类似的信息，所有的服务都已经成功运行。

#### 查看Dashboard
![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVN2f4LJfhmAHluepprsgsQVP827WXCNPMnR2CyhLQa0K1OS2CIJoQ34A/640?wx_fmt=png)

此时修改你本地的Hosts

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNrlK9zZia4FzmnYNlftMZ5yKWYD2BEg3iaA86zfKPYrHf2glzMWCHDiazQ/640?wx_fmt=png)

这样的话，因为我们的Kubernetes 是支持 nginx-ingress的，所以你可以直接访问Master的物理IP来访问这些服务，不需要做任何转换。

首先我们可以打开dashboard 从中查到eureka.服务器的具体ip, 然后访问eurka 服务。

#### 查看注册中心

在页面中你可以发现，在Kubernetes集群里，我们启动了3个eureka服务，它们相互注册，组成了一个高可用集群。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNs2JYZwy9O8W4TUfgToqIy9anhDqUNicOM5ibYF6XPneeMBHKAJD5YVwQ/640?wx_fmt=png)

其次，我们在Grafana 中导入 jvm 的监控项目

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVN3E4Ca3Y0eXE7TQHcMS5S7XCdVpCZwU3yuicgGibQfo26oCcdnETcx4rw/640?wx_fmt=png)

这样Grafana可以帮助我们把 各个Java服务的具体状态做一个收集，完成我们需要的监控。

#### 前端验证

此时 我们打开 http://www.demo.com 的网页。

我们可以点击页面上的 get 请求按键，模拟发出请求，随后我们就会发现页面里显示出的信息在不断变化。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVN7KmWicEBhsicdxzZUKichOVtn3GP1rliagsly7h6NSN2PeSdsr9xSEL9bw/640?wx_fmt=png)

在页面显示的内容里，我们可以清楚地发现，我们的消息在不同实例里处理，如果有一个实例出现了故障是不会影响我们现在的业务的。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNT3XjLFBKnURMeFtEr8rgBBxibKmIFTIoJ8X9aUL7NeddwWBkrKwjocA/640?wx_fmt=png)

好了开始验证整个系统。

#### 模拟验证

使用一个简单的脚本 模拟每3秒从前端访问一次后端。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNMg1kZPMNjScULGJcicGKDEuTGAaXEjBibtibLZbpF0pQ0aRfjJ9sT31mw/640?wx_fmt=png)

#### 调用关系验证

首先打开zipkin  zipkin.demo.com

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNYu2pb6wI6KKVLX4wa8evwEhg5vibnoic1NSAP68On1tZJU56HtzyeNsA/640?wx_fmt=png)

点击具体的请求，可以查看到每次请求在内部的细节。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNmomJef8BKLIibpRDZZ6HSV3vPDYPMMIpjRRziaibemUAgEYmqqXff0J5g/640?wx_fmt=png)

#### 限流熔断验证

其次 打开 sentinel 站点，这个站点可以监控，也可以对微服务进行限流，限速，熔断等操作。（密码口令都是 sentinel）

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNpDS7xLM5btov1TwMdzzJlCh3YNFPxmzvmbKGINGwZCMSzXrd7ibg2UQ/640?wx_fmt=png)

进入控制台后，我们可以发现所有的服务已经自动被发现，并存在于左边的菜单。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNdVkCeYyHeg3rmcCl46iaJGTqBU8ZEqDy90Y08rdjJZUMtze9KbhzjUw/640?wx_fmt=png)

分别点开 a b c 3个服务，可以看到规律的周期访问，和我们的脚本的测试速度是一致的。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNkLJwmpqzh2icrljBicb0lk4oC1wszyHocDIkokibkKhUcal41SMFkic0NA/640?wx_fmt=png)

Sentinel 里面内含强大的监控，流控 降级等功能，具体的使用，可以慢慢学习，相信你一定会受益良多。

#### 应用状态验证

打开Grafana的监控页，你可以查看所有应用的状态，包括heap 大小，启动时间，错误数目 等等。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNLPXNhk2yMLYjOMQB9Jicra2icicVUxU297hWEicblSbYf2fxbT46lJlNbQ/640?wx_fmt=png)

通过这张图你可以了解每个应用本身的状态，使用了多少内存，响应的代码是多少，jvm 使用情况。相信此时 你已经对各个组件的情况，监控都有了一个全面了解。一个基于 Kubernetes 的微服务架构已经开始工作了。

![图片](https://mmbiz.qpic.cn/mmbiz_png/z9BgVMEm7YslvbbuJof2shlPibCdb4zVNudp0iaZt1fDTUjtJe9hEkyk8rad8WdqaOKXnvtGpgB33JXVyjaNcGxA/640?wx_fmt=png)

最后送一张常用的系统架构图，希望大家能通过本文对高可用微服务如何架设 Kubernetes 上有一个基本的了解，将本文讨论的东西用于实践。谢谢！

如果您喜欢本文，欢迎点击右上角，把文章分享到朋友圈~~
如果有想了解和学习的知识点或技术点，也可以留言给若飞安排分享

**·END·**

**相关阅读：**

-

[微服务架构-设计总结](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650348667&idx=1&sn=fa8aec8cd09a448235ba0b21e27d99b4&chksm=83006899b477e18fdb56322a98f156aaa0745b35137e3c0c6bbe0a940f8a7a24a4eaf3318625&scene=21#wechat_redirect)

-

[为什么微服务一定要有网关？](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650348663&idx=1&sn=f476299d36695fead2eff2d7a29bad16&chksm=83006895b477e1831c66d7709b52a74246d97986157587a14785a51b4e23248fc1a327841a47&scene=21#wechat_redirect)

-

[主流微服务全链路监控系统之战](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650348314&idx=1&sn=84c54dd629f219ca80a157939e5c546f&chksm=83006ff8b477e6ee2c006d3f3b393c2787b110d8123927e5c3a7639bc4515dc09ccdc4eb8845&scene=21#wechat_redirect)

-

[微服务架构的两个永恒话题：分布式事务、服务治理](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650347046&idx=1&sn=baa54a1c1215db4a244708191e829647&chksm=830062c4b477ebd243f428a21247413cfbc6016c46b6b1066f5a5243f5d8fd7510d575ee216f&scene=21#wechat_redirect)

-

[微服务架构实施原理详解](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650346739&idx=1&sn=f9855c471d182e468d823cab80ce53f1&chksm=83006011b477e907f1641eb217f797afb1a088b8c826c152d6dd658649a4e0ec570da7396be8&scene=21#wechat_redirect)

-

[微服务的简介和技术栈](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650346693&idx=1&sn=cbb4a27496a01aaf19c651484116d55e&chksm=83006027b477e93118c61fb80b0d55dc5ff68c92e8aab67708e0ca2e9781b7eb2dc3692cd0cf&scene=21#wechat_redirect)

-

[微服务架构实施原理详解](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650344432&idx=1&sn=898b6138222c1d79765ad0c70ce1f9ab&chksm=83007f12b477f604fc44e77b90f24bac64b200be2404a3769502eba6b73dccef13cee3ecfe2e&scene=21#wechat_redirect)

-

[王者荣耀为什么不使用微服务架构？](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650344407&idx=1&sn=3d116030d84c8f0643ca558ec56c4de3&chksm=83007f35b477f62362cb206d509cd09dda7f871521b01f7fb284aa94874e387b7050506ff081&scene=21#wechat_redirect)

-

[漫谈何时从单体架构迁移到微服务？](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650344355&idx=1&sn=437b23d2c595195dc4bbe578f06744be&chksm=83007f41b477f657781904693611999c409207f96f9dc60ed9eeac98315f878d5cf424b31b17&scene=21#wechat_redirect)

-

[微服务架构和相关的组件](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650344150&idx=1&sn=8c11f738dd0b57c72d729c35d6aaa5b5&chksm=83007e34b477f722656f75c726d40960437c6b39b9dd7e17cdaf5a6c9209703cdaa0835b905d&scene=21#wechat_redirect)

-

[微服务划分的姿势](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650344285&idx=1&sn=5ec97f34732c81aa4f678c8a49c03d1d&chksm=83007fbfb477f6a95c13837f91fed426a2b16c7a8f2c64beb3f1e4c084170c994b2c26bbf948&scene=21#wechat_redirect)

-

[为什么在做微服务设计的时候需要DDD？](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650344313&idx=1&sn=aff90e1093ae4534ef8c02eb4d9de734&chksm=83007f9bb477f68de466fe8ee5407ad467d4d4d4b347fc7b4bb0252a728f633298e1acec1c43&scene=21#wechat_redirect)

-

[图解微服务技术架构体系](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650344089&idx=1&sn=c4b4ee614057cde549081e62793a4809&chksm=83007e7bb477f76dfb79d899792e5f83d890c00fd2af580b46bfc4fed0bdaf76d822d78e4285&scene=21#wechat_redirect)

-

[浅谈微服务体系中的分层设计和领域划分](http://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ==&mid=2650343846&idx=1&sn=e83f8a6208ec3cbeea586b5014908988&chksm=83007d44b477f452f057d371a26ddbf46fa2567f7432c4f544ade73be9906e0af2ca7de925e1&scene=21#wechat_redirect)

>

作者：xiaojiaqi

来源：‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍https://github.com/xiaojiaqi/deploy-microservices-to-a-Kubernetes-cluster‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍‍

版权申明：内容来源网络，版权归原创者所有。除非无法确认，我们都会标明作者及出处，如有侵权烦请告知，我们会立即删除并表示歉意。谢谢!

**架构师**

我们都是架构师！

![图片](https://mmbiz.qpic.cn/mmbiz/sXiaukvjR0RB58TtkIHwhn4lpsqLnZgian9d5tr1BibP7XpibGTFFib1nq9YuYq209XZUEfCOqMzepDOBbN9KD9wMSg/640?wx_fmt=jpeg)

****关注**架构师(JiaGouX)，添加“星标”**

**获取每天技术干货，一起成为牛逼架构师**

**技术群请****加若飞：****1321113940 ****进架构师群**

投稿、合作、版权等邮箱：**admin@137x.com**
