---
schema_version: 1
article_uid: jiagoux:2023-09-10:fccda0f3
account: jiagoux
title: 轻松搞定分布式 token 校验
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650388683&sn=60216ffd3e3e81d96ad498f214b491ce
published_at: '2023-09-10T22:28:00+08:00'
collected_at: '2026-12-16T01:10:00+08:00'
archived_at: '2026-12-16T01:15:54+08:00'
author: 架构师
digest: ''
content_hash: sha256:d0e3fdaf17aefa9b33bcfc476452315e50172859e70f18f83cd624fc83ce5650
short_hash: fccda0f3
repost_of: null
---

架构师（JiaGouX）

我们都是架构师！
架构未来，你来不来？

**
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

前言

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

今天就是简简单单的校验，去校验token，然后就好了，但是区别是啥呢，咱们这边有个大冤种就是这个 GateWay。此外这边的全部代码都是在WhiteHolev0.7里面的，可见的。

由于这个玩意，咱们不好再像以前直接去在拦截器里面去搞事情。而且说实话，请求那么多，如果全部都在GateWay去做的话，我是真的懒得去写那些啥配置了，到时候放行哪些接口都会搞乱。

所以问题背景就是在分布式微服务的场景下，如何去更好地校验token。并且通过我们的token我们可以做到单点登录。

**
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

** token存储**

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

既然我们要校验，那么我们要做的就是拿到这个token，那么首先要做的就是生成token，然后存储token，我们的流程是这样的：

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BtpIia603MI8HricIxWNXqcU99WudSLfXoTznqG47miaM0tm75CeGibgymA/640?wx_fmt=png)

那么在这里的话，和先前不一样的是，由于咱们的这个其实是一个多端的，所以的话咱们不仅仅有PC端还有移动端（当然移动端的作者也是我这个大冤种）所以token的话也是要做到多端的。那么这样的话，我们就要对上次做一点改动。

这里的话，和上次不一样的地方有两个。

```

```

****# **Token 存储实体**

这里新建了一个token的实体，用来存储到redis里面。

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BYajrjfC4wxBiazTmibPdWghiajSacQt2IH29eBlf9yXZFnGltoRhRkBrA/640?wx_fmt=png)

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
`@Data``@AllArgsConstructor``@NoArgsConstructor``public class LoginToken {``    //这个是我们的存储Redis里面的Token``    private String PcLoginToken;``    private String MobileLoginToken;``    private String LoginIP;``}`
```

**# login 业务代码**

之后就是我们修改后的代码了。这个也就是和先前做了一点改动，主要是做多端的token嘛。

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
-
```
`@Service``public class loginServiceImpl implements LoginService {``    @Autowired``    UserService userService;``    @Autowired``    RedisUtils redisUtils;``    //为安全期间这里也做一个20防刷``    @Override``    public R Login(LoginEntity entity) {``        String username = entity.getUsername();``        String password = entity.getPassword();``        password=password.replaceAll(" ","");``        if(redisUtils.hasKey(RedisTransKey.getLoginKey(username))){``            return R.error(BizCodeEnum.OVER_REQUESTS.getCode(),BizCodeEnum.OVER_REQUESTS.getMsg());``        }``        redisUtils.set(RedisTransKey.setLoginKey(username),1,20);``        UserEntity User = userService.getOne(``                new QueryWrapper<UserEntity>().eq("username", username)``        );``        if(User!=null){``            if(SecurityUtils.matchesPassword(password,User.getPassword())){``                //登录成功，签发token,按照平台类型去签发不同的Token``                String token = JwtTokenUtil.generateToken(User);``                //登录成功后，将userid--->token存redis，便于做登录验证``                String ipAddr = GetIPAddrUtils.GetIPAddr();``                if(entity.getType().equals(LoginType.PcType)){``                    LoginToken loginToken = new LoginToken(token,null,ipAddr);``                    redisUtils.set(RedisTransKey.setTokenKey(User.getUserid()+":"+LoginType.PcType)``                            ,loginToken,7, TimeUnit.DAYS``                    );``                    return Objects.requireNonNull(R.ok(BizCodeEnum.SUCCESSFUL.getMsg())``                                    .put(LoginType.PcLoginToken, token))``                                    .put("userid",User.getUserid());``                }else if (entity.getType().equals(LoginType.MobileType)){``                    LoginToken loginToken = new LoginToken(null,token,ipAddr);``                    redisUtils.set(RedisTransKey.setTokenKey(User.getUserid()+":"+LoginType.MobileType)``                            ,loginToken,7, TimeUnit.DAYS``                    );``                    return Objects.requireNonNull(R.ok(BizCodeEnum.SUCCESSFUL.getMsg())``                                    .put(LoginType.PcLoginToken, token))``                                    .put("userid",User.getUserid());``                } else {``                    return R.error(BizCodeEnum.NUNKNOW_LGINTYPE.getCode(),BizCodeEnum.NUNKNOW_LGINTYPE.getMsg());``                }``            }else {``                return R.error(BizCodeEnum.BAD_PUTDATA.getCode(),BizCodeEnum.BAD_PUTDATA.getMsg());``            }``        }else {``            return R.error(BizCodeEnum.NO_SUCHUSER.getCode(),BizCodeEnum.NO_SUCHUSER.getMsg());``        }``    }``}`
```

**# 枚举类修改**

同样的这里和先前的枚举类有一点不一样，主要是多了一点东西。

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BSoZcZVawE7WCSpW9VXB6l3jh2QQqtc2eaMQT3cwslfD2wvmZGzibsGQ/640?wx_fmt=png)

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
`public enum BizCodeEnum {``    UNKNOW_EXCEPTION(10000,"系统未知异常"),``    VAILD_EXCEPTION(10001,"参数格式校验失败"),``    HAS_USERNAME(10002,"已存在该用户"),``    OVER_REQUESTS(10003,"访问频次过多"),``    OVER_TIME(10004,"操作超时"),``    BAD_DOING(10005,"疑似恶意操作"),``    BAD_EMAILCODE_VERIFY(10007,"邮箱验证码错误"),``    REPARATION_GO(10008,"请重新操作"),``    NO_SUCHUSER(10009,"该用户不存在"),``    BAD_PUTDATA(10010,"信息提交错误，请重新检查"),``    NOT_LOGIN(10011,"用户未登录"),``    BAD_LOGIN_PARAMS(10012,"请求异常！触发5次以上账号将保护性封禁"),``    NUNKNOW_LGINTYPE(10013,"平台识别异常"),``    BAD_TOKEN(10014,"token校验失败"),``    SUCCESSFUL(200,"successful");``    private int code;``    private String msg;``    BizCodeEnum(int code,String msg){``        this.code = code;``        this.msg = msg;``    }``    public int getCode() {``        return code;``    }``    public String getMsg() {``        return msg;``    }``}`
```

当然同样的，多的东西还有几个异常类，这个其实就是继承了Exception。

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
`/**`` * 校验用户登录时，参数不对的情况，此时可能是恶意爬虫`` * */``public class BadLoginParamsException extends Exception{``    public BadLoginParamsException(){}``    public BadLoginParamsException(String message){``        super(message);``    }``}`
```

-
-
-
-
-
-
```
`public class BadLoginTokenException extends Exception{``    public BadLoginTokenException(){}``    public BadLoginTokenException(String message){``        super(message);``    }``}`
```

-
-
-
-
-
-
```
`public class NotLoginException extends Exception{``    public NotLoginException(){}``    public NotLoginException(String message){``        super(message);``    }``}`
```

其他的倒还是和先前的保持一致。

**# 存储效果**

那么到此我们在登录部分完成了对token的存储，但是这个是在服务端，现在这个玩意已经存到了咱们的redis里面：

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BqvgJYxmTHMYHGLOMnj9LiaBOOlFOEJ70gict2XB1UmeiaWpJyAYPzZDew/640?wx_fmt=png)

**# 客户端存储**

现在我们服务端已经存储好了，那么接下来就是要在客户端进行存储。这个也好办，我们直接来看到完整的用户登录代码就知道了。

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
`<template>``  <div>``    <el-form :model="formLogin" :rules="rules" ref="ruleForm" label-width="0px" >``      <el-form-item prop="username">``        <el-input v-model="formLogin.username" placeholder="账号">``          <i slot="prepend" class="el-icon-s-custom"/>``        </el-input>``      </el-form-item>``      <el-form-item prop="password">``        <el-input type="password" placeholder="密码" v-model="formLogin.password">``          <i slot="prepend" class="el-icon-lock"/>``        </el-input>``      </el-form-item>``      <el-form-item prop="code">``        <el-row :span="24">``          <el-col :span="12">``            <el-input v-model="formLogin.code" auto-complete="off"  placeholder="请输入验证码" size=""></el-input>``          </el-col>``          <el-col :span="12">``            <div class="login-code" @click="refreshCode">``              <!--验证码组件-->``              <s-identify :identifyCode="identifyCode"></s-identify>``            </div>``          </el-col>``        </el-row>``      </el-form-item>``      <el-form-item>``        <div class="login-btn">``          <el-button type="primary" @click="submitForm()" style="margin-left: auto;width: 35%">登录</el-button>``          <el-button type="primary" @click="goRegister" style="margin-left: 27%;width: 35%" >注册</el-button>``        </div>``      </el-form-item>``    </el-form>``  </div>``</template>``<script>``import SIdentify from "../../components/SIdentify/SIdentify";``export default {``  name: "loginbyUserName",``  components: { SIdentify },``  data() {``    return{``      formLogin: {``        username: "",``        password: "",``        code: ""``      },``      identifyCodes: '1234567890abcdefjhijklinopqrsduvwxyz',//随机串内容``      identifyCode: '',``      // 校验``      rules: {``        username:``          [``            { required: true, message: "请输入用户名", trigger: "blur" }``          ],``        password: [``          { required: true, message: "请输入密码(区分大小写)", trigger: "blur" }``        ],``        code: [``          { required: true, message: "请输入验证码", trigger: "blur" }``        ]``      }``    }``  },``  mounted () {``    // 初始化验证码``    this.identifyCode = ''``    this.makeCode(this.identifyCodes, 4)``  },``  methods:{``    refreshCode () {``      this.identifyCode = ''``      this.makeCode(this.identifyCodes, 4)``    },``    makeCode (o, l) {``      for (let i = 0; i < l; i++) {``        this.identifyCode += this.identifyCodes[this.randomNum(0, this.identifyCodes.length)]``      }``    },``    randomNum (min, max) {``      return Math.floor(Math.random() * (max - min) + min)``    },``    submitForm(){``      if (this.formLogin.code.toLowerCase() !== this.identifyCode.toLowerCase()) {``        this.$message.error('请填写正确验证码')``        this.refreshCode()``      }``      else {``        //这边后面做一个提交，服务器验证，通过之后获得token``        this.axios({``          url: "/user/user/login",``          method: 'post',``          data:{``            "username":this.formLogin.username,``            "password":this.formLogin.password,``            "type": "PcType",``          }``        }).then((res)=>{``            res = res.data``          if (res.code===10001){``            alert("请将对应信息填写完整！")``          }else if(res.code===0){``            alert("登录成功")``            localStorage.setExpire("LoginToken",res.PcLoginToken,this.OverTime)``            localStorage.setExpire("userid",res.userid,this.OverTime)``            this.$router.push({ path: '/userinfo', query: {'userid':res.userid} });``          }else {``            alert(res.msg);``          }``        })``      }``    },``    goRegister(){``      this.$router.push("/register")``    }``  },``}``</script>``<style scoped>``</style>`
```

这里的话，咱们对localStorage做了一点优化：

这个代码是在main.js直接搞的。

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
`Storage.prototype.setExpire=(key, value, expire) =>{``  let obj={``    data:value,``    time:Date.now(),``    expire:expire``  };``  localStorage.setItem(key,JSON.stringify(obj));``}``//Storage优化``Storage.prototype.getExpire= key =>{``  let val =localStorage.getItem(key);``  if(!val){``    return val;``  }``  val =JSON.parse(val);``  if(Date.now()-val.time>val.expire){``    localStorage.removeItem(key);``    return null;``  }``  return val.data;``}`
```

这个this.OverTime 就是一个全局变量，就是7天过期的意思。

**
**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YK9e7vHy9IQATwibKVicOpXZibX8VOvBrnF39NdpXQMwdpyIgN0ibicEwRdge0mXthxjHagHgwpWhrsibvMZFibaQC6vQ/640?wx_fmt=png)

token验证

![图片](https://mmbiz.qpic.cn/mmbiz_png/orc2J6rib40bATuJM23UiaHQ0tsVpvjgyuhk7To5zFqb2fyL9pCr1U7hfeKJELCht0KxWnuias6TLibMdcRhM7QhyQ/640?wx_fmt=png)

前面咱们说完了这个存储，那么现在的话咱们就是验证服务了。首先我们来看到什么地方需要验证。

我们拿这个为例子：

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BMTFyBzibSvXc1E2vNdl7CYX6Tl0ct0vJ7fESuToqrJUYrFvbFwfxOqQ/640?wx_fmt=png)

主页的话，都是get请求，没啥技术含量，不过我不介意再水一篇博客~。那么就是咱们这个页面需要。

那么在这里的话我先说一下执行流程，这样的话咱们完整的案例就起来了：

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BAux859eHORORYV0FEXz2FgXDchuh66F4QIUng9AYpic0XaHyS0tQfGg/640?wx_fmt=png)

**# 前端提交**

那么现在咱们来看看前端的代码：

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
`<script>``export default {``  name: "myspace",``  data() {``    return {``    }``  },``  created() {``    //先对token再进行验证``    let loginToken = localStorage.getExpire("LoginToken");``    let userid = localStorage.getExpire("userid");``    //这个只有用户自己才能进入，自己只能进入自己对应的MySpace``    if(loginToken==null && userid==null){``      alert("检测到您未登录，请先登录")``      this.$router.push({path: "/login"});``    }else {``        //发送token验证token是否正常，否则一样不给过``      this.axios({``        url: "/user/user/space/isLogin",``        method: 'get',``        headers: {``          "userid": userid,``          "loginType": "PcType",``          "loginToken": loginToken,``        },``        params: {``          'userid': userid,``        }``      }).then((res)=>{``        res = res.data;``        if (!(res.code === 0)) {``          alert(res.msg)``          this.$router.push({path: "/login"});``        }``      }).catch((err)=>{``        alert("未知异常，请重新登录")``        this.$router.push({path: "/login"});``      });``    }``  }``}``</script>`
```

前面的那些玩意没啥用，咱们直接看到这个实际执行的代码。

**# 后端校验**

ok，现在咱们可以来聊聊这个后端的校验了，这个还是很重要的，也是咱们今天的主角。

那么在开始的时候咱们说了这个使用拦截器的方案并不是可行的，而且在后面可能我们还需要在业务处理的时候拿到token去解析里面的东西，完成一些处理，到时候在拦截器的时候也不好处理。而且重点是并不是所有的接口都要的，但是也不是少部分的接口不要，这TM就尴尬了，那么如何破局。那么此时我们就需要定位到每一个具体的方法上面，那么问题不就解决了，这个咋搞，诶嘿，搞个切面+注解不就完了。

**自定义注解**

先定义一个注解

-
-
-
-
-
```
`@Target(ElementType.METHOD)``@Retention(RetentionPolicy.RUNTIME)``public @interface NeedLogin {``    String value() default "";``}`
```

这个注解我放在了common组件下：

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BGoEemEkrawDHb8M42j2RVxkGdKyRXOsgU8j8haDV3bYKiav3G5FzNiaw/640?wx_fmt=png)

**切面处理**

**
**

那么之后就是咱们的切面了，我们刚刚定义的异常处理类都是在这个切面上处理的。

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BWpKVpnvwCOQX1UUK3iblmaZHdud4ia4kyrfaAI7dZnOAwUDuvibibJ98pg/640?wx_fmt=png)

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
`public class VerificationAspect {``    @Autowired``    RedisUtils redisUtils;``    @Pointcut("@annotation(com.huterox.common.holeAnnotation.NeedLogin)")``    public void verification() {}``    /**``     * 环绕通知 @Around ,当然也可以使用 @Before (前置通知)  @After (后置通知)就算了``     * @param proceedingJoinPoint``     * @return``     * 我们这里再直接抛出异常，反正有那个谁统一异常类``     */``    @Around("verification()")``    public Object verification(ProceedingJoinPoint proceedingJoinPoint) throws Throwable{``        RequestAttributes requestAttributes = RequestContextHolder.getRequestAttributes();``        ServletRequestAttributes servletRequestAttributes = (ServletRequestAttributes) requestAttributes;``        assert servletRequestAttributes != null;``        HttpServletRequest request = servletRequestAttributes.getRequest();``        //分登录的设备进行验证``        String loginType = request.getHeader("loginType");``        String userid = request.getHeader("userid");``        String tokenUser = request.getHeader("loginToken");``        String tokenKey = RedisTransKey.getTokenKey(userid + ":" + loginType);``        if(tokenUser==null || userid==null || loginType==null){``            throw new BadLoginParamsException();``        }``        if(redisUtils.hasKey(tokenKey)){``            if(loginType.equals(LoginType.PcType)){``                Object o = redisUtils.get(tokenKey);``                LoginToken loginToken = JSON.parseObject(o.toString(), LoginToken.class);``                if(!loginToken.getPcLoginToken().equals(tokenUser)){``                    throw new BadLoginTokenException();``                }``            }else if (loginType.equals(LoginType.MobileType)){``                Object o = redisUtils.get(tokenKey);``                LoginToken loginToken = JSON.parseObject(o.toString(), LoginToken.class);``                if(!loginToken.getMobileLoginToken().equals(tokenUser)){``                    throw new BadLoginTokenException();``                }``            }``        }else {``            throw new NotLoginException();``        }``        return proceedingJoinPoint.proceed();``    }``}`
```

**使用**

那么接下来就是使用了。我们来看到这个：

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BJDZLqmhVxdcHJfsxKzCTYWG3cW2Iib3VxYVAhnlBmib4VOEAhBms5Keg/640?wx_fmt=png)

这个是我们的controller，作用就是用来检验这个用户本地的token对不对的，那么实现的服务类啥也没有：

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BYncEWS95KpTYGlMDeHfQ3DOaDdj7434seVEuMCTjOfxNbDlRibQpIzQ/640?wx_fmt=png)

之后我们来看到咱们的一个效果：

![图片](https://mmbiz.qpic.cn/mmbiz_png/sXiaukvjR0RBhgypJeliabwz4Ua1utjQ6BaWngHDFiaWdUOicHMKYicVqhtibvrZDjKXcKc7VXf4ibSdJ3X3V0EmvicUWw/640?wx_fmt=png)

可以看到在进入页面的时候，钩子函数会请求咱们的这个接口，然后的话，咱们通过这个接口的话可以看到验证的效果。这里验证通过了。

##

##
```

```

```

```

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

作者：Huterox

来源：blog.csdn.net/FUTEROX/article/details/127288002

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
