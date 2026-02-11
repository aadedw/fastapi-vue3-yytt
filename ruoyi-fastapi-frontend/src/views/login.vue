<template>
  <div class="login">
    <el-form ref="loginRef" :model="loginForm" :rules="loginRules" class="login-form">
      <h3 class="title">{{ title }}</h3>
      <el-form-item prop="username">
        <el-input
          v-model="loginForm.username"
          type="text"
          size="large"
          auto-complete="off"
          placeholder="账号"
        >
          <template #prefix><svg-icon icon-class="user" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item prop="password">
        <el-input
          v-model="loginForm.password"
          type="password"
          size="large"
          auto-complete="off"
          placeholder="密码"
          @keyup.enter="handleLogin"
        >
          <template #prefix><svg-icon icon-class="password" class="el-input__icon input-icon" /></template>
        </el-input>
      </el-form-item>
      <el-form-item prop="code" v-if="captchaEnabled && loginForm.verificationMethod === 'captcha'">
        <el-input
          v-model="loginForm.code"
          size="large"
          auto-complete="off"
          placeholder="验证码"
          style="width: 63%"
          @keyup.enter="handleLogin"
        >
          <template #prefix><svg-icon icon-class="validCode" class="el-input__icon input-icon" /></template>
        </el-input>
        <div class="login-code">
          <img :src="codeUrl" @click="getCode" class="login-code-img"/>
        </div>
      </el-form-item>
      <el-form-item prop="smsCode" v-if="loginForm.verificationMethod === 'sms'">
        <el-input
          v-model="loginForm.smsCode"
          size="large"
          auto-complete="off"
          placeholder="短信验证码"
          style="width: 63%"
          @keyup.enter="handleLogin"
        >
          <template #prefix><svg-icon icon-class="message" class="el-input__icon input-icon" /></template>
        </el-input>
        <div class="login-sms-code">
          <el-button 
            type="primary" 
            size="large" 
            :disabled="smsCodeDisabled"
            @click="handleSendSmsCode"
            style="height: 40px;"
          >
            {{ smsCodeButtonText }}
          </el-button>
        </div>
      </el-form-item>
      <el-form-item>
        <div class="verification-method">
          <el-radio-group v-model="loginForm.verificationMethod" @change="onVerificationMethodChange">
            <el-radio value="captcha">图片验证码</el-radio>
            <el-radio value="sms">短信验证码</el-radio>
          </el-radio-group>
        </div>
      </el-form-item>
      <el-checkbox v-model="loginForm.rememberMe" style="margin:0px 0px 25px 0px;">记住密码</el-checkbox>
      <el-form-item style="width:100%;">
        <el-button
          :loading="loading"
          size="large"
          type="primary"
          style="width:100%;"
          @click.prevent="handleLogin"
        >
          <span v-if="!loading">登 录</span>
          <span v-else>登 录 中...</span>
        </el-button>
        <div style="float: right;" v-if="register">
          <router-link class="link-type" :to="'/register'">立即注册</router-link>
        </div>
      </el-form-item>
    </el-form>
    <!--  底部  -->
    <div class="el-login-footer">
      <span>{{ footerContent }}</span>
    </div>
  </div>
</template>

<script setup>
import { getCodeImg, sendSmsCode } from "@/api/login";
import Cookies from "js-cookie";
import { encrypt, decrypt } from "@/utils/jsencrypt";
import useUserStore from '@/store/modules/user'
import defaultSettings from '@/settings'

const title = import.meta.env.VITE_APP_TITLE;
const footerContent = defaultSettings.footerContent
const userStore = useUserStore();
const route = useRoute();
const router = useRouter();
const { proxy } = getCurrentInstance();

const loginForm = reactive({
  username: "",
  password: "",
  rememberMe: false,
  code: "",
  uuid: "",
  smsCode: "",
  verificationMethod: "captcha" // 默认使用图片验证码
});

const loginRules = {
  username: [{ required: true, trigger: "blur", message: "请输入您的账号" }],
  password: [{ required: true, trigger: "blur", message: "请输入您的密码" }],
  code: [{ required: true, trigger: "change", message: "请输入验证码" }],
  smsCode: [{ required: true, trigger: "change", message: "请输入短信验证码" }]
};

const codeUrl = ref("");
const loading = ref(false);
// 验证码开关
const captchaEnabled = ref(true);
// 注册开关
const register = ref(false);
const redirect = ref(undefined);

// 短信验证码相关状态
const smsCodeDisabled = ref(false);
const smsCodeButtonText = ref("获取验证码");
let smsCodeTimer = null;

watch(route, (newRoute) => {
    redirect.value = newRoute.query && newRoute.query.redirect;
}, { immediate: true });

async function handleLogin() {
  proxy.$refs.loginRef.validate(async valid => {
    if (valid) {
      loading.value = true;
      if (loginForm.rememberMe) {
        Cookies.set("username", loginForm.username, { expires: 30 });
        Cookies.set("password", encrypt(loginForm.password), { expires: 30 });
        Cookies.set("rememberMe", loginForm.rememberMe, { expires: 30 });
      } else {
        Cookies.remove("username");
        Cookies.remove("password");
        Cookies.remove("rememberMe");
      }
      // 收集登录信息
      const getLoginInfo = async () => {
        return {
          browser: navigator.userAgent,
          os: navigator.platform,
          loginTime: new Date().toISOString()
        };
      };
      
      const login_info = await getLoginInfo();
      const loginParams = {
        username: loginForm.username,
        password: loginForm.password,
        verificationMethod: loginForm.verificationMethod,
        login_info: login_info
      };
      
      if (loginForm.verificationMethod === 'captcha') {
        loginParams.code = loginForm.code;
        loginParams.uuid = loginForm.uuid;
      } else if (loginForm.verificationMethod === 'sms') {
        loginParams.sms_code = loginForm.smsCode;
      }
      
      console.log('发送登录请求，参数：', JSON.stringify(loginParams, null, 2));
      
      userStore.login(loginParams).then(() => {
        const query = route.query;
        const otherQueryParams = Object.keys(query).reduce((acc, cur) => {
          if (cur !== "redirect") {
            acc[cur] = query[cur];
          }
          return acc;
        }, {});
        router.push({ path: redirect.value || "/", query: otherQueryParams });
      }).catch(() => {
        loading.value = false;
        if (captchaEnabled.value && loginForm.verificationMethod === 'captcha') {
          getCode();
        }
      });
    }
  });
}

function handleSendSmsCode() {
  if (!loginForm.username) {
    proxy.$message.error('请输入用户名');
    return;
  }
  
  smsCodeDisabled.value = true;
  smsCodeButtonText.value = '发送中...';
  
  sendSmsCode(loginForm.username).then(res => {
    proxy.$message.success('短信验证码已发送到用户绑定的手机号');
    let countDown = 60;
    smsCodeButtonText.value = `${countDown}秒后重新获取`;
    smsCodeTimer = setInterval(() => {
      countDown--;
      if (countDown <= 0) {
        clearInterval(smsCodeTimer);
        smsCodeDisabled.value = false;
        smsCodeButtonText.value = "获取验证码";
      } else {
        smsCodeButtonText.value = `${countDown}秒后重新获取`;
      }
    }, 1000);
  }).catch(() => {
    smsCodeDisabled.value = false;
    smsCodeButtonText.value = "获取验证码";
  });
}

function onVerificationMethodChange() {
  loginForm.code = '';
  loginForm.uuid = '';
  loginForm.smsCode = '';
}

function getCode() {
  getCodeImg().then(res => {
    captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled;
    register.value = res.registerEnabled === undefined ? false : res.registerEnabled;
    if (captchaEnabled.value) {
      codeUrl.value = "data:image/gif;base64," + res.img;
      loginForm.uuid = res.uuid;
    }
  });
}

function getCookie() {
  const username = Cookies.get("username");
  const password = Cookies.get("password");
  const rememberMe = Cookies.get("rememberMe");
  if (username) {
    loginForm.username = username;
  }
  if (password) {
    loginForm.password = decrypt(password);
  }
  if (rememberMe !== undefined) {
    loginForm.rememberMe = Boolean(rememberMe);
  }
}

getCode();
getCookie();
</script>

<style lang='scss' scoped>
.login {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  background-image: url("../assets/images/login-background.jpg");
  background-size: cover;
}
.title {
  margin: 0px auto 30px auto;
  text-align: center;
  color: #707070;
}

.login-form {
  border-radius: 6px;
  background: #ffffff;
  width: 400px;
  padding: 25px 25px 5px 25px;
  z-index: 1;
  .el-input {
    height: 40px;
    input {
      height: 40px;
    }
  }
  .input-icon {
    height: 39px;
    width: 14px;
    margin-left: 0px;
  }
}
.login-tip {
  font-size: 13px;
  text-align: center;
  color: #bfbfbf;
}
.login-code {
  width: 33%;
  height: 40px;
  float: right;
  img {
    cursor: pointer;
    vertical-align: middle;
  }
}
.el-login-footer {
  height: 40px;
  line-height: 40px;
  position: fixed;
  bottom: 0;
  width: 100%;
  text-align: center;
  color: #fff;
  font-family: Arial;
  font-size: 12px;
  letter-spacing: 1px;
}
.login-code-img {
  height: 40px;
  padding-left: 12px;
}

.verification-method {
  display: flex;
  justify-content: center;
  width: 100%;
}

.login-sms-code {
  width: 33%;
  height: 40px;
  float: right;
}
</style>
