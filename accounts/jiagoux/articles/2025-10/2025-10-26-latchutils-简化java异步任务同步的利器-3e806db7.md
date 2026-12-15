---
schema_version: 1
article_uid: jiagoux:2025-10-26:3e806db7
account: jiagoux
title: LatchUtils：简化Java异步任务同步的利器
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650407482&sn=8de123df2e8c335b1108ceaa7f013ff9
published_at: '2025-10-26T22:28:00+08:00'
collected_at: '2026-12-16T01:10:00+08:00'
archived_at: '2026-12-16T01:15:58+08:00'
author: 架构师
digest: ''
content_hash: sha256:c06a43a0013f560681c698d131206c08c362dec274255ada74ccd446f2277481
short_hash: 3e806db7
repost_of: null
---

架构师（JiaGouX）

我们都是架构师！
架构未来，你来不来？

在Java应用开发中，为了提升系统性能和响应速度，我们经常需要将一些耗时操作（如调用外部API、查询数据库、复杂计算等）进行异步并行处理。当主流程需要等待所有这些并行任务执行完毕后再继续时，我们通常会用到 `ExecutorService`、  `CountDownLatch` 等并发工具。

然而，直接使用这些原生工具，往往意味着需要编写一些重复的、模式化的“胶水代码”，这不仅增加了代码量，也让核心业务逻辑显得不够清晰。

为了解决这个问题，我封装了一个名为 `LatchUtils` 的轻量级工具类。它能够以一种极其简洁的方式来组织和管理这一类异步任务。

详细代码

#

其代码如下，后面会有使用说明和示例以及和传统实现代码的对比

```
`import java.util.LinkedList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executor;
import java.util.concurrent.TimeUnit;

public class LatchUtils {

    private static final ThreadLocal<List<TaskInfo>> THREADLOCAL = ThreadLocal.withInitial(LinkedList::new);

    public static void submitTask(Executor executor, Runnable runnable) {
        THREADLOCAL.get().add(new TaskInfo(executor, runnable));
    }

    private static List<TaskInfo> popTask() {
        List<TaskInfo> taskInfos = THREADLOCAL.get();
        THREADLOCAL.remove();
        return taskInfos;
    }

    public static boolean waitFor(long timeout, TimeUnit timeUnit) {
        List<TaskInfo> taskInfos = popTask();
        if (taskInfos.isEmpty()) {
            return true;
        }
        CountDownLatch latch = new CountDownLatch(taskInfos.size());
        for (TaskInfo taskInfo : taskInfos) {
            Executor executor = taskInfo.executor;
            Runnable runnable = taskInfo.runnable;
            executor.execute(() -> {
                try {
                    runnable.run();
                } finally {
                    latch.countDown();
                }
            });
        }
        boolean await = false;
        try {
            await = latch.await(timeout, timeUnit);
        } catch (Exception ignored) {
        }
        return await;
    }

    private static final class TaskInfo {
        private final Executor executor;
        private final Runnable runnable;

        public TaskInfo(Executor executor, Runnable runnable) {
            this.executor = executor;
            this.runnable = runnable;
        }
    }
}`
```

核心思想

#

`LatchUtils` 的设计哲学是：多次提交，一次等待。

-

• **任务注册:** 在主流程代码中，可以先通过 `LatchUtils.submitTask()` 提交Runnable任务和其对应的Executor（该线程池用来执行这个Runnable）。

-

• **执行并等待:** 当并行任务都提交完毕后，你只需调用一次 `LatchUtils.waitFor()`。关注工众号：码猿技术专栏，回复关键词：1111 获取阿里内部Java性能调优手册！该方法会立即触发所有已注册任务的执行，并阻塞等待所有任务执行完成或超时。

API 概览

#

这个工具类对外暴露的接口极其简单，只有两个核心静态方法：

### submitTask()
```
`public static void submitTask(Executor executor, Runnable runnable)`
```

**功能:** 提交一个异步任务。

**参数:**

-

• **executor:**`java.util.concurrent.Executor` - 指定执行此任务的线程池。

-

• **runnable:**`java.lang.Runnable` - 需要异步执行的具体业务逻辑。

### waitFor()
```
`public static boolean waitFor(long timeout, TimeUnit timeUnit)`
```

**功能:** 触发所有已提交任务的执行，并同步等待它们全部完成。

**参数:**

-

• **timeout:**`long` - 最长等待时间。

-

• **timeUnit:**`java.util.concurrent.TimeUnit` - 等待时间单位。

**返回值:**

-

• **true:** 如果所有任务在指定时间内成功完成。

-

• **false:** 如果等待超时。

**注意:** 该方法在执行后会自动清理当前线程提交的任务列表，因此可以重复使用。

实战示例

#

让我们来看一个典型的应用场景：一个聚合服务需要同时调用用户服务、订单服务和商品服务，拿到所有结果后再进行下一步处理。

```
`import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class Main {

    public static void main(String[] args) {
        // 1. 准备一个线程池
        ExecutorService executorService = Executors.newFixedThreadPool(3);

        System.out.println("主流程开始，准备分发异步任务...");

        // 2. 提交多个异步任务
        // 任务一：获取用户信息
        LatchUtils.submitTask(executorService, () -> {
            try {
                System.out.println("开始获取用户信息...");
                Thread.sleep(1000); // 模拟耗时
                System.out.println("获取用户信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        });

        // 任务二：获取订单信息
        LatchUtils.submitTask(executorService, () -> {
            try {
                System.out.println("开始获取订单信息...");
                Thread.sleep(1500); // 模拟耗时
                System.out.println("获取订单信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        });

        // 任务三：获取商品信息
        LatchUtils.submitTask(executorService, () -> {
            try {
                System.out.println("开始获取商品信息...");
                Thread.sleep(500); // 模拟耗时
                System.out.println("获取商品信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        });

        System.out.println("所有异步任务已提交，主线程开始等待...");

        // 3. 等待所有任务完成，最长等待5秒
        boolean allTasksCompleted = LatchUtils.waitFor(5, TimeUnit.SECONDS);

        // 4. 根据等待结果继续主流程
        if (allTasksCompleted) {
            System.out.println("所有异步任务执行成功，主流程继续...");
        } else {
            System.err.println("有任务执行超时，主流程中断！");
        }

        // 5. 关闭线程池
        executorService.shutdown();
    }
}`
```

输出结果:

```
`主流程开始，准备分发异步任务...
所有异步任务已提交，主线程开始等待...
开始获取商品信息...
开始获取用户信息...
开始获取订单信息...
获取商品信息成功！
获取用户信息成功！
获取订单信息成功！
所有异步任务执行成功，主流程继续...`
```

从这个例子中可以看到，业务代码变得非常清晰。我们只需要关注“提交任务”和“等待结果”这两个动作，而无需关心 `CountDownLatch` 的初始化、`countDown()` 的调用以及异常处理等细节。

对比：如果不使用 LatchUtils

#

为了更好地理解 `LatchUtils` 带来的价值，让我们看看要实现与上面完全相同的功能，用传统的Java并发API需要如何编写代码。
通常有两种主流方式：使用 `CountDownLatch` 或使用 `CompletableFuture`。

### 方式一：直接使用 CountDownLatch

这是最经典的方式，开发者需要手动管理 `CountDownLatch` 的生命周期。

```
`import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class ManualCountDownLatchExample {

    public static void main(String[] args) {
        // 1. 准备一个线程池
        ExecutorService executorService = Executors.newFixedThreadPool(3);

        // 2. 手动初始化 CountDownLatch，数量为任务数
        CountDownLatch latch = new CountDownLatch(3);

        System.out.println("主流程开始，准备分发异步任务...");

        // 3. 提交任务，并在每个任务的 finally 块中手动调用 latch.countDown()
        // 任务一：获取用户信息
        executorService.execute(() -> {
            try {
                System.out.println("开始获取用户信息...");
                Thread.sleep(1000);
                System.out.println("获取用户信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            } finally {
                latch.countDown(); // 手动减一
            }
        });

        // 任务二：获取订单信息
        executorService.execute(() -> {
            try {
                System.out.println("开始获取订单信息...");
                Thread.sleep(1500);
                System.out.println("获取订单信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            } finally {
                latch.countDown(); // 手动减一
            }
        });

        // 任务三：获取商品信息
        executorService.execute(() -> {
            try {
                System.out.println("开始获取商品信息...");
                Thread.sleep(500);
                System.out.println("获取商品信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            } finally {
                latch.countDown(); // 手动减一
            }
        });

        System.out.println("所有异步任务已提交，主线程开始等待...");

        // 4. 手动调用 latch.await() 进行等待
        boolean allTasksCompleted = false;
        try {
            allTasksCompleted = latch.await(5, TimeUnit.SECONDS);
        } catch (InterruptedException e) {
            // 需要处理中断异常
            Thread.currentThread().interrupt();
            System.err.println("主线程在等待时被中断！");
        }

        // 5. 根据等待结果继续主流程
        if (allTasksCompleted) {
            System.out.println("所有异步任务执行成功，主流程继续...");
        } else {
            System.err.println("有任务执行超时，主流程中断！");
        }

        // 6. 关闭线程池
        executorService.shutdown();
    }
}`
```

### 方式二：使用 CompletableFuture

使用 `CompletableFuture` 实现，其代码如下

```
`import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class CompletableFutureExample {

    public static void main(String[] args) {
        // 1. 准备一个线程池
        ExecutorService executorService = Executors.newFixedThreadPool(3);

        System.out.println("主流程开始，准备分发异步任务...");

        // 2. 创建 CompletableFuture 任务
        CompletableFuture<Void> userFuture = CompletableFuture.runAsync(() -> {
            try {
                System.out.println("开始获取用户信息...");
                Thread.sleep(1000);
                System.out.println("获取用户信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, executorService);

        CompletableFuture<Void> orderFuture = CompletableFuture.runAsync(() -> {
            try {
                System.out.println("开始获取订单信息...");
                Thread.sleep(1500);
                System.out.println("获取订单信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, executorService);

        CompletableFuture<Void> productFuture = CompletableFuture.runAsync(() -> {
            try {
                System.out.println("开始获取商品信息...");
                Thread.sleep(500);
                System.out.println("获取商品信息成功！");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, executorService);

        System.out.println("所有异步任务已提交，主线程开始等待...");

        // 3. 使用 CompletableFuture.allOf 将所有任务组合起来
        CompletableFuture<Void> allFutures = CompletableFuture.allOf(userFuture, orderFuture, productFuture);

        // 4. 等待组合后的 Future 完成
        try {
            allFutures.get(5, TimeUnit.SECONDS);
            System.out.println("所有异步任务执行成功，主流程继续...");
        } catch (Exception e) {
            // 需要处理多种异常，如 InterruptedException, ExecutionException, TimeoutException
            System.err.println("任务执行超时或出错，主流程中断！ " + e.getMessage());
        }

        // 5. 关闭线程池
        executorService.shutdown();
    }
}`
```

对比分析

#

特性

LatchUtils

手动CountDownLatch

CompletableFuture.allOf

**代码简洁性****极高**

。业务逻辑和并发控制分离，核心代码清晰。

**中等**

。需要在每个任务中嵌入latch.countDown()，分散了关注点。

**较高**

。链式调用风格，但需要创建多个Future对象。

**状态管理****自动**

。工具类内部自动管理CountDownLatch。

**手动**

。需要自己创建、维护和传递CountDownLatch实例。

**自动**

。由CompletableFuture框架管理任务状态。

**错误处理****简化**

。waitFor内部处理InterruptedException，仅返回布尔值。

**复杂**

。需要显式地在finally中countDown()，并为主线程的await()处理InterruptedException。

**复杂**

。get()方法会抛出多种受检异常，需要统一处理。

**关注点分离****优秀**

。开发者只需关注“提交”和“等待”两个动作。

**一般**

。并发控制逻辑（countDown()）侵入到了业务Runnable中。

**良好**

。任务的定义和组合是分开的，但仍需处理组合后的Future。

**易用性****非常简单**

。几乎没有学习成本。

**需要理解CountDownLatch**

。容易忘记countDown()或错误处理。

**需要理解CompletableFuture**

。API较为丰富，有一定学习曲线。

#### 结论很明显：

对于“分发一组并行任务，然后等待它们全部完成”这一特定但常见的模式，LatchUtils 通过适度的封装，极大地简化了开发者的工作。

它隐藏了并发控制的复杂性，让业务代码回归其本质，从而提高了代码的可读性和可维护性。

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

作者：白露与泡影

来源：blog.csdn.net/m0_69632475/article/details/153260382

版权申明：内容来源网络，仅供学习研究，版权归原创者所有。如有侵权烦请告知，我们会立即删除并表示歉意。谢谢!

**架构师**

我们都是架构师！

![图片](https://mmbiz.qpic.cn/mmbiz/sXiaukvjR0RB58TtkIHwhn4lpsqLnZgian9d5tr1BibP7XpibGTFFib1nq9YuYq209XZUEfCOqMzepDOBbN9KD9wMSg/640?wx_fmt=jpeg)

****关注**架构师(JiaGouX)，添加“星标”**

**获取每天技术干货，一起成为牛逼架构师**

**技术群请****加若飞：****1321113940 ****进架构师群**

投稿、合作、版权等邮箱：**admin@137x.com**
